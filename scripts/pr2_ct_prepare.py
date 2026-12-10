"""Prepare the approved ChangeTwin v1.0 and native navigation specification."""
from collections import Counter,defaultdict
from decimal import Decimal
import subprocess
from task007_common import *
from inventory_model import inventory
from backup_model import backup

PACK=ROOT/'tasks/PR2-ChangeTwin'
OUT=ROOT/'reports/PR2-CT'
MAT=OUT/'specification'
STAGE=ROOT/'.runtime/pr2-ct'
CHECKPOINT=ROOT/'models/checkpoints/pr2-ct-before.archimate'
SOURCE_ID='PR2-ChangeTwin-v1.0'
CT_VIEW='TO-BE. PR2-CT. ChangeTwin — риск-ориентированная проверка изменений'

def main():
    OUT.mkdir(parents=True,exist_ok=True);MAT.mkdir(parents=True,exist_ok=True);STAGE.mkdir(parents=True,exist_ok=True)
    # The supplied kit was extracted at repository root; preserve it in its intended task directory.
    if not PACK.exists():
        for path in [ROOT/'TASK-PR2-CT.md',ROOT/'VALIDATION.md',ROOT/'README.md']+[p for d in ['spec','registers','examples'] for p in (ROOT/d).rglob('*') if p.is_file()]:
            save(PACK/path.relative_to(ROOT),path.read_bytes())
    inputs={relative(p):sha(p) for p in PACK.rglob('*') if p.is_file()}
    texts={relative(p):p.read_text(encoding='utf-8-sig') for p in PACK.rglob('*') if p.suffix in {'.md','.yaml'}}
    tables={p.name:records(p) for p in (PACK/'registers').glob('*.csv')}
    working=ROOT/'models/sbertech.archimate';inv=inventory(working)
    if not (OUT/'before.json').exists():
        b=backup(working);save(CHECKPOINT,working.read_bytes())
        git=lambda *a:subprocess.run(['git','-c','safe.directory='+ROOT.as_posix(),*a],cwd=ROOT,capture_output=True,encoding='utf-8').stdout
        save_json(OUT/'before.json',{'model_sha256':sha(working),'backup':b,'counts':inv['counts'],
            'git_status':git('status','--short'),'git_head':git('rev-parse','HEAD').strip(),
            'old_sources':records(ROOT/'research/sources.csv'),'old_claims':records(ROOT/'research/claims.csv'),
            'input_sha256':inputs,'kit_origin':'Repository-root kit copied byte-exact to tasks/PR2-ChangeTwin',
            'original_source_sha256':sha(ROOT/'models/baseline/source.archimate')})
    before=load_json(OUT/'before.json');old=inventory(CHECKPOINT)
    save_json(OUT/'before-inventory.json',old)
    oi={o['id']:o for o in old['objects']};views={o['id']:o for o in old['objects'] if o['category']=='views'}
    if set(r['archi_id'] for r in tables['model-elements.csv'])!={o['id'] for o in old['objects'] if o['category']=='elements'}:
        raise ValueError('Input object registry differs from current checkpoint; reconcile before mutation')
    if set(r['archi_id'] for r in tables['model-views.csv'])!=set(views):raise ValueError('Input view registry differs')
    for r in tables['reuse-existing.csv']+tables['portfolio-groups.csv']:
        obj=oi[r['archi_id']]
        if obj['type']!=r['type'] or obj['name']!=r['name']:raise ValueError('UUID/type/name mismatch '+r['archi_id'])
    existing_ct=[o for o in old['objects'] if o['name'].lower().find('changetwin')>=0]
    if existing_ct:raise ValueError('Earlier ChangeTwin exists; perform explicit semantic migration before this initial-build specification')
    reqs=tables['requirements.csv'];unique(reqs,'id');trace=tables['traceability.csv'];comps=tables['components-functions.csv']
    if len(reqs)!=26 or len(comps)!=7 or Counter(r['moscow'] for r in reqs)!=Counter({'Must':18,'Should':7,'Could':1}):raise ValueError('Requirements/component cardinality')
    score_rows=[]
    for r in reqs:
        score=sum(Decimal(r[k])*w for k,w in [('value_25',25),('core_20',20),('safety_20',20),('innovation_15',15),('dependency_10',10),('stakeholder_10',10)])/100
        if score!=Decimal(r['score']):raise ValueError('Weighted score differs '+r['id'])
        score_rows.append({**r,'calculated_score':format(score,'.2f')})
    score_by_id={r['id']:r for r in score_rows}
    for t in trace:
        r=score_by_id[t['requirement_id']]
        if t['priority']!=r['moscow'] or tokens(t['component_ids'])!=tokens(r['components']) or tokens(t['function_ids'])!=tokens(r['functions']):raise ValueError('Traceability differs '+r['id'])
    elements=[];relationships=[];claims=[];docs={};props={};labels={};deps=[]
    def claim(key,text,status='P'):
        cid='CT-CL-'+key
        claims.append({'claim_id':cid,'statement':text,'status':status,'source_ids':SOURCE_ID,
            'premise_claim_ids':'','rationale':'Согласованный проектный комплект ChangeTwin v1.0; не подтверждение работающего продукта/интеграции.',
            'as_of':'2026-12-10','scope':'ПР №2; только ChangeTwin','verification_needed':'Критерии — проектные; продуктовые испытания, спрос и преимущества не проверены.'})
        return cid
    def add(key,t,name,status='P',description='',extra=None):
        cid=claim(key,description or name,status)
        elements.append({'id':key,'type':t,'name':name,'action':'create_or_reuse','status':status,'source_ids':SOURCE_ID,
            'claim_ids':cid,'as_of':'2026-12-10','rationale':description or 'Проектный элемент согласованной концепции ChangeTwin v1.0',
            'architecture_state':'TO-BE','scope':'Проектная архитектура ChangeTwin, не AS-IS СберТеха'})
        labels[key]={'name':name,'status':status};docs[key]=description or name
        props[key]={'Концепция':'ChangeTwin v1.0','Проверка':'Проект; MVP/испытания не выполнены',**(extra or {})};return key
    def dep(key,uuid):
        o=oi[uuid];deps.append({'id':key,'xml_id':uuid,'type':o['type'],'name':o['name']})
        status={p['key']:p['value'] for p in o['properties']}.get('Статус','U')
        labels[key]={'name':o['name'],'status':status};return key
    reuse={}
    for i,r in enumerate(tables['reuse-existing.csv'],1):reuse[r['model_property_ID'] or 'GITVERSE']=dep('CT-REUSE-'+str(i).zfill(2),r['archi_id'])
    groups=[dep('NAV-GROUP-'+str(i).zfill(2),r['archi_id']) for i,r in enumerate(tables['portfolio-groups.csv'])]
    enterprise=next(o for o in old['objects'] if any(p['key']=='ID' and p['value']=='ENT-001' for p in o['properties']))
    dep('NAV-ENTERPRISE',enterprise['id'])
    consultant='id-683fc2a906e0400a9cc9aa78e25b94e3';dep('NAV-CONSULTING',consultant)
    sts=['Покупатель: ИТ-директор / CTO заказчика','Руководитель инженерной платформы заказчика','Архитектор / аналитик заказчика',
        'Разработчик / QA заказчика','DevOps / SRE заказчика','Владелец процесса / ИБ / аудит заказчика','СберТех: предполагаемый поставщик и внутренний потребитель']
    for i,n in enumerate(sts,1):add(f'CT-ST{i:02}','Stakeholder',n,description='Проектная категория заинтересованности; не новая должность/подразделение СберТеха.')
    add('CT-DRV01','Driver','Сложность критических межсистемных изменений')
    add('CT-ASM01','Assessment','Ошибки перехода могут проходить обычные тесты, а полная репетиция дорога',description='Проектная постановка проблемы; применимость конкретному клиенту и экономия требуют проверки.')
    for i,n in enumerate(['Корректность бизнес-операций','Экономия инженерного времени','Контролируемый риск и стоимость проверок'],1):add(f'CT-VAL{i:02}','Value',n)
    goals=['Снизить риск нарушения критических бизнес-операций','Не препятствовать частым некритичным релизам',
        'Сократить трудозатраты на переходные сценарии','Использовать существующий инженерный стек','Ограничить стоимость дополнительных проверок']
    for i,n in enumerate(goals,1):add(f'CT-BR{i:02}','Goal',n)
    short=['Точные идентификаторы изменения','Версии и владелец бизнес-инвариантов','Происхождение и полнота связей','Анализ diff в зарегистрированном контексте',
        'Риск L0/L1/L2–L3/unknown','Выбор обязательных проверок и бюджета','Изолированный контур и очистка','Проверка бизнес-инвариантов',
        'Воспроизводимый контрпример','Композиция переходных сценариев','Объяснимый отчёт и покрытие','Статус MR/QG и актуальность перед релизом',
        'Граф с учётом телеметрии','Рекомендации без автоправки production','Кеширование с ключом актуальности','Отраслевые шаблоны с утверждением',
        'Изоляция данных, сети и эффектов','RBAC и журналирование','Данные для воспроизведения','Цель p95 анализа ≤ 30 с',
        'Проектные RTO 4 ч / RPO 15 мин','Unknown и timeout не дают PASS','Объяснимость назначения проверки','Очередь исполнителей и квоты',
        'GitVerse и один CI/CD','Проверяемые адаптеры к существующим продуктам']
    for r,name in zip(score_rows,short):
        priority={'Must':'M','Should':'S','Could':'C'}[r['moscow']]
        add(r['id'],'Requirement',f'[{priority}] '+name,description=r['requirement'],extra={
            **r,'MoSCoW':r['moscow'],'Score':r['calculated_score'],'Полный текст':r['requirement'],'Критерий приёмки':r['acceptance'],
            'Функции':r['functions'],'Компоненты':r['components'],'Бизнес-цели':r['business_requirements']})
    add('CT-PROD01','Product','Platform V ChangeTwin (концепция)',extra={'Правообладание':'U/P — проект СберТеха, права не предопределены',
        'Самостоятельность предложения':'P — предполагаемый модуль Works; самостоятельная поставка после проверки спроса',
        'Распространение':'P — лицензия по сервисам/командам + настройка и поддержка','Использование':'P — внутренний пилот; реальных установок нет',
        'Жизненный цикл':'Концепция v1.0; не MVP','Продуктовое семейство':'H — возможный модуль Works/Orchestra R'})
    add('CT-CAP01','Capability','Риск-ориентированная проверка изменений')
    for i,n in enumerate(['Анализ риска изменения','Проверка переходных состояний','Выдача доказательств и статуса'],1):add(f'CT-SVC{i:02}','ApplicationService',n)
    add('CT-APP01','ApplicationComponent','ChangeTwin — логическая система',description='Семь логических частей, не требование семи микросервисов. Изолированное исполнение переиспользует существующие инструменты.')
    fn_names=['Анализ изменения','Версионирование графа и области влияния','Согласование и версии инвариантов','Риск, выбор проверок и бюджет',
        'Композиция переходных сценариев','Оркестрация изолированного исполнения','Проверка доказательств и актуальности']
    for r,fn in zip(comps,fn_names):
        add(r['component_id'],'ApplicationComponent',r['component_name'],description=r['function_description'],extra={'Функция':r['function_id']})
        add(r['function_id'],'ApplicationFunction',fn,description=r['function_description'],extra={'Реализующий компонент':r['component_id']})
    datanames=['Diff / commit SHA / artifact digest','Граф зависимостей + provenance','Версионируемые бизнес-инварианты','Зарегистрированные тесты и управляемые шаги',
        'План испытаний и ресурсный бюджет','Доказательства, покрытие и контрпримеры','Статус и ключ актуальности результата']
    for i,n in enumerate(datanames,1):add(f'CT-D{i:02}','DataObject',n)
    processes=[('CT-EVT01','BusinessEvent','PR/MR: опубликовано изменение'),('CT-BP01','BusinessProcess','Стандартный CI и review — всегда'),
        ('CT-BP02','BusinessProcess','Лёгкий асинхронный анализ ChangeTwin'),('CT-BP03','BusinessProcess','Оценить риск и полноту контекста'),
        ('CT-BP04','BusinessProcess','L0: SKIP_ADDITIONAL\nобычный CI продолжается'),('CT-BP05','BusinessProcess','L1: выбранные контрактные / интеграционные тесты'),
        ('CT-BP06','BusinessProcess','L2–L3: выборочные переходные испытания в изоляции'),('CT-BP07','BusinessProcess','Unknown / timeout / бюджет:\nINCONCLUSIVE → ручная эскалация'),
        ('CT-BP08','BusinessProcess','Получить результат в пределах проверенного объёма'),('CT-BP09','BusinessProcess','Перед релизом: проверить актуальность\nSTALE → повторная оценка'),
        ('CT-BP10','BusinessProcess','Существующий CI/QG и ответственный принимают решение'),('CT-BP11','BusinessProcess','Обычное внедрение / canary / мониторинг')]
    for key,t,n in processes:add(key,t,n,'H','Референсный процесс предполагаемого заказчика; не фактический регламент/инсталляция СберТеха.')
    def rel(key,t,s,d,name,status='P',extra=None):
        cid=claim(key,name+('; предполагаемая интеграция, интерфейсы требуют проверки' if status=='H' else ''),status)
        relationships.append({'id':key,'type':t+'Relationship','name':name,'source_id':s,'target_id':d,'status':status,
            'source_ids':SOURCE_ID,'claim_ids':cid,'as_of':'2026-12-10','rationale':name,
            'architecture_state':'TO-BE','scope':'Проект ChangeTwin v1.0; AS-IS продукты не изменяются','extra':extra or {}})
        return key
    rel('CT-R-INTEREST','Association','CT-ST01','CT-DRV01','Интерес покупателя к контролю риска')
    rel('CT-R-PROBLEM','Association','CT-DRV01','CT-ASM01','Оценка проектной проблемы')
    rel('CT-R-MOTIVE','Influence','CT-ASM01','CT-BR01','Мотивирует снижение риска')
    for t in trace:
        rid=t['requirement_id']
        for goal in sorted(tokens(t['business_requirements'])):rel('CT-R-'+rid+'-'+goal,'Realization',rid,goal,'Требование способствует бизнес-цели')
        for fn in sorted(tokens(t['function_ids'])):rel('CT-R-'+fn+'-'+rid,'Realization',fn,rid,'Проектная функция обеспечивает требование; проверяется критерием приёмки')
    for i in range(1,8):
        c=f'CT-C{i:02}';f=f'CT-F{i:02}'
        rel('CT-R-PART-'+c,'Composition','CT-APP01',c,'Логическая часть ChangeTwin')
        rel('CT-R-ASSIGN-'+c,'Assignment',c,f,'Ответственность компонента за функцию')
        svc='CT-SVC01' if i<=4 else 'CT-SVC02' if i<=6 else 'CT-SVC03'
        rel('CT-R-SVC-'+f,'Realization',f,svc,'Функция реализует предоставляемое поведение')
    for i in range(1,4):rel(f'CT-R-OFFER-{i}','Aggregation','CT-PROD01',f'CT-SVC{i:02}','Состав перспективного предложения услуг')
    rel('CT-R-CAP','Realization','CT-SVC02','CT-CAP01','Проверка переходов реализует проектную способность')
    access=[(1,1,'read'),(2,2,'readwrite'),(3,3,'readwrite'),(4,4,'read'),(4,5,'write'),(5,4,'read'),(5,5,'read'),(6,5,'read'),(6,6,'write'),(7,6,'read'),(7,7,'readwrite')]
    for f,d,mode in access:rel(f'CT-R-DATA-{f}-{d}','Access',f'CT-F{f:02}',f'CT-D{d:02}','Доступ к проектным данным: '+mode,extra={'accessType':mode})
    process_edges=[('CT-EVT01','CT-BP01'),('CT-EVT01','CT-BP02'),('CT-BP02','CT-BP03')]+[
        ('CT-BP03',f'CT-BP{i:02}') for i in [4,5,6,7]]+[(f'CT-BP{i:02}','CT-BP08') for i in [4,5,6,7]]+[
        ('CT-BP08','CT-BP09'),('CT-BP09','CT-BP10'),('CT-BP01','CT-BP10'),('CT-BP10','CT-BP11')]
    for i,(s,d) in enumerate(process_edges,1):rel(f'CT-R-PROC-{i:02}','Triggering',s,d,
        'Альтернатива по политике риска' if s=='CT-BP03' else 'Передача управления по условиям; не автоматический PASS','H')
    rel('CT-R-FRESHNESS','Serving','CT-SVC03','CT-BP09','Предоставление доказательств для передрелизной проверки','H')
    # Payload-specific project integrations. They never alter the source product's AS-IS status.
    integrations=[('GITVERSE','CT-C01','PR/MR, diff, SHA и webhook',False),('PA-PRD-074','CT-C07','Статус, evidence key и результат QG',True),
        ('PA-PRD-058','CT-C02','Импорт архитектурной модели',False),('PA-PRD-059','CT-C02','Импорт зависимостей и provenance',False),
        ('PA-PRD-253','CT-C06','План управляемого исполнения',True),('PA-PRD-071','CT-C06','Запуск зарегистрированных E2E шагов',True),
        ('PA-PRD-067','CT-C06','Контрактные проверки',True),('PA-PRD-065','CT-C05','Зарегистрированные тесты/планы',False),
        ('PA-PRD-061','CT-C06','Синтетические испытательные данные',False)]
    bays=[]
    for i,(asis,ct,payload,reverse) in enumerate(integrations,1):
        oldkey=reuse[asis];s,d=(ct,oldkey) if reverse else (oldkey,ct)
        rid=rel(f'CT-R-INT-{i:02}','Flow',s,d,payload,'H');bays.append({'asis':oldkey,'ct':ct,'relation':rid,'source':s,'target':d})
    save_json(MAT/'data.json',{'elements':elements,'relationships':relationships,'dependencies':deps,'labels':labels,
        'documentation':docs,'extra_properties':props,'requirements':score_rows,'traceability':trace,'bays':bays,
        'groups':groups,'reuse':reuse,'views_before':list(views),'view_name':CT_VIEW,'source_id':SOURCE_ID,
        'input_sha256':inputs})
    for name,data in [('elements.csv',elements),('relationships.csv',[{k:v for k,v in r.items() if k!='extra'} for r in relationships]),
        ('claims.csv',claims),('requirements.csv',score_rows),('traceability.csv',trace),('dependencies.csv',deps)]:save(MAT/name,csv_data(data))
    save_json(OUT/'audit.json',{'input_matches_known_snapshot':before['model_sha256']=='231109d5eb6bacc9c55674547389f800910a8a934d6e3553be5cdd7ed5fb87e9',
        'existing_ct_objects':len(existing_ct),'existing_ea00':sum(o['name'].startswith('EA-00') for o in views.values()),
        'migration':'No v0.2 or earlier EA-00 found; old→new migration not applicable',
        'requirements':26,'priorities':dict(Counter(r['moscow'] for r in reqs)),'weighted_scores':'PASS',
        'reuse_verified':len(tables['reuse-existing.csv']),'groups_verified':len(groups),'baseline_views':len(views),
        'registry_files_read':{k:len(v) for k,v in tables.items()},'documents_read':list(texts)})
    print('Prepared',len(elements),'elements,',len(relationships),'relationships; 26 requirements, 7 components; baseline views',len(views))

if __name__=='__main__':main()
