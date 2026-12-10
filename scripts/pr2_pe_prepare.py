"""Prepare ProductExit v1.1 from the approved package; preserve all previous work."""
from collections import Counter
from decimal import Decimal
import subprocess,sys,os
from task007_common import *
from model_common import read_model,properties,kind
from inventory_model import inventory
from backup_model import backup

PACK=ROOT/'tasks/PR2-ProductExit';OUT=ROOT/'reports/PR2-PE';MAT=OUT/'specification'
STAGE=ROOT/'.runtime/pr2-pe';CHECKPOINT=ROOT/'models/checkpoints/pr2-pe-before.archimate'
SOURCE_ID='PR2-ProductExit-v1.1';VIEW='TO-BE. PR2-PE. ProductExit — оптимизация коммерческого портфеля'

def main():
    for p in [PACK,OUT,MAT,STAGE]:p.mkdir(parents=True,exist_ok=True)
    kit=['README.md','CHANGELOG.md','TASK-PR2-PE.md','VALIDATION.md','validate_package.py']
    kit+=['spec/'+n for n in ['01-product-concept.md','02-optimization-economics.md','03-archimate-view.md','04-requirements-quality.md','05-comparison-sources.md']]
    kit+=['registers/'+n for n in ['baseline.json','business-requirements.csv','comparison.csv','components-functions.csv','core-mechanisms.csv','requirements.csv','reuse-existing.csv','sources.csv','traceability.csv','view-contract.json']]
    kit+=['examples/'+n for n in ['optimize_demo.py','calendar_demo.py','expected-results.json','calendar-expected-results.json']]
    for name in kit:
        dest=PACK/name
        if not dest.exists():save(dest,(ROOT/name).read_bytes())
    inputs={relative(p):sha(p) for p in PACK.rglob('*') if p.is_file()}
    texts={relative(p):p.read_text(encoding='utf-8-sig') for p in PACK.rglob('*.md')}
    tables={p.name:records(p) for p in (PACK/'registers').glob('*.csv')}
    if not (OUT/'before.json').exists():
        working=ROOT/'models/sbertech.archimate';save(CHECKPOINT,working.read_bytes())
        save_json(OUT/'before.json',{'model_sha256':sha(working),'backup':backup(working),'counts':inventory(working)['counts'],
            'old_sources':records(ROOT/'research/sources.csv'),'old_claims':records(ROOT/'research/claims.csv'),
            'original_source_sha256':sha(ROOT/'models/baseline/source.archimate'),'input_sha256':inputs,
            'git_status':subprocess.run(['git','status','--short'],cwd=ROOT,capture_output=True,text=True).stdout})
    old=read_model(CHECKPOINT);oi={e.get('id'):e for e in old.iter() if e.get('id')}
    bykey={p['value']:e for e in old.iter('element') for p in properties(e) if p['key']=='ID'}
    if 'EA-00' not in bykey or 'CT-VIEW' not in bykey:raise ValueError('EA-00/CT prerequisite missing')
    save_json(OUT/'before-inventory.json',inventory(CHECKPOINT))
    checks=[]
    for script in ['examples/optimize_demo.py','examples/calendar_demo.py','validate_package.py']:
        cmd=[sys.executable,str(PACK/script)]+(['--model',str(CHECKPOINT)] if script=='validate_package.py' else [])
        p=subprocess.run(cmd,cwd=PACK,capture_output=True,encoding='utf-8',errors='replace',env={**os.environ,'PYTHONUTF8':'1'})
        save(OUT/(Path(script).stem+'.log'),p.stdout+'\n'+p.stderr)
        checks.append({'script':script,'exit_code':p.returncode,'status':'PASS' if p.returncode==0 else 'FAIL'})
        if p.returncode:raise ValueError('Package check failed '+script)
    save_json(OUT/'package-checks.json',checks)
    deps=[];labels={};reuse=[]
    for i,r in enumerate(tables['reuse-existing.csv'],1):
        e=oi[r['archi_id']];p={x['key']:x['value'] for x in properties(e)}
        if (kind(e),e.get('name'),p.get('ID'),p.get('Статус'))!=(r['type'],r['name'],r['model_property_ID'],r['existing_status']):raise ValueError('Reuse mismatch '+r['prd'])
        k='PE-REUSE-'+r['prd'];deps.append({'id':k,'xml_id':r['archi_id'],'type':r['type'],'name':r['name']})
        labels[k]={'name':r['name'],'status':p.get('Статус','U')};reuse.append({**r,'key':k,'verification':'PASS'})
    deps.append({'id':'EA-00','xml_id':bykey['EA-00'].get('id'),'type':'ArchimateDiagramModel','name':bykey['EA-00'].get('name')})
    elements=[];relationships=[];docs={};props={};claims=[]
    def claim(k,text,status):
        cid='PE-CL-'+k
        claims.append({'claim_id':cid,'statement':text,'status':status,'source_ids':SOURCE_ID,'premise_claim_ids':'',
            'rationale':'Согласованное проектное решение ProductExit v1.1; не факт эксплуатации или доказанное преимущество',
            'as_of':'2026-12-10','scope':'ProductExit v1.1 / TO-BE / '+k,
            'verification_needed':'Реализация и пилот; интеграции требуют проверки API и полномочий'})
        return cid
    def element(k,t,name,doc='',extra=None):
        elements.append({'id':k,'type':t,'name':name,'action':'create_or_update','status':'P','source_ids':SOURCE_ID,
            'claim_ids':claim(k,name,'P'),'as_of':'2026-12-10','rationale':doc or 'Согласованная концепция ProductExit v1.1',
            'architecture_state':'TO-BE','scope':'Предполагаемая система поддержки решений, не AS-IS СберТеха'})
        labels[k]={'name':name,'status':'P'};docs[k]=doc or name;props[k]=extra or {};props[k]['Редакция']='1.1'
        return k
    def rel(k,t,s,d,name,status='P',extra=None):
        row={'id':k,'type':t+'Relationship','name':name,'source_id':s,'target_id':d,'status':status,'source_ids':SOURCE_ID,
            'claim_ids':claim(k,name,status),'as_of':'2026-12-10','rationale':name+'; проектная связь, не действующая интеграция',
            'architecture_state':'TO-BE','scope':'ProductExit v1.1'}
        if extra:row['extra']=extra
        relationships.append(row);return k
    stakeholders=['CFO — покупатель / финансовый владелец','CPO / CCO — коммерческий портфель','CIO / архитектор — зависимости','Юрист — договоры и согласия','Клиент — сохранение обязательств','Финансовый аналитик — подготовка решения','Аудит — проверяемость эффекта']
    for i,s in enumerate(stakeholders,1):element(f'PE-ST{i:02}','Stakeholder',s,'Проектная категория заинтересованности заказчика; не подразделение СберТеха')
    element('PE-DRV01','Driver','Избыточная стоимость коммерческого портфеля')
    element('PE-AS01','Assessment','Распределённая стоимость ≠ фактически устранимая','Аналитическое основание согласованной концепции; не измеренный факт конкретного предприятия')
    element('PE-VAL01','Value','Реальная экономия при сохранении обязательств')
    element('PE-CAP01','Capability','Совместное портфельное решение и контроль эффекта')
    for r in tables['business-requirements.csv']:element(r['id'],'Goal',r['requirement'],extra={'Заинтересованные стороны':r['stakeholder']})
    reqs=[]
    short={'PE-FR02':'Устранимые расходы и календарь обязательств','PE-FR03':'Граф: клиент → продукт → ИС → расход','PE-FR04':'Допустимые переходы и договорные запреты','PE-FR07':'Совместная оптимизация относительно baseline','PE-FR08':'Даты, зависимости и план освобождения','PE-FR12':'Факт платежей ≠ прогноз экономии','PE-NFR03':'Точность и воспроизводимость финансов','PE-NFR04':'Unknown не разрешает вывод / экономию','PE-FR14':'Калибруемые модели оттока'}
    for r in tables['requirements.csv']:
        score=sum(Decimal(r[k])*w for k,w in zip(['value_25','core_20','safety_20','innovation_15','dependency_10','stakeholder_10'],[25,20,20,15,10,10]))/100
        if score!=Decimal(r['score']):raise ValueError('Score mismatch')
        row={**r,'calculated_score':str(score)};reqs.append(row)
        extra={**r,'Полный текст':r['requirement'],'MoSCoW':r['moscow'],'Score':str(score),'Весовая оценка':str(score),'Критерий приёмки':r['acceptance'],
            'Связь с BR/функциями':r['business_requirements']+' / '+r['functions'],'Источник требования':SOURCE_ID}
        element(r['id'],'Requirement',r['id']+' · '+r['moscow']+' · '+short.get(r['id'],r['requirement']),r['requirement']+'\nОбоснование: '+r['rationale']+'\nПриёмка: '+r['acceptance'],extra)
        for g in r['business_requirements'].split(';'):rel('PE-R-REQGOAL-'+r['id']+'-'+g,'Realization',r['id'],g,'Требование реализует бизнес-цель')
        for f in r['functions'].split(';'):rel('PE-R-TRACE-'+f+'-'+r['id'],'Realization',f,r['id'],'Функция реализует требование; критерий в свойствах')
    element('PE-PROD01','Product','Platform V ProductExit — коммерческое предложение','Проект самостоятельного аналитического предложения; продажа, спрос и реестр ПО не подтверждены',
        {'Правообладание':'P — предполагается СберТех','Самостоятельность предложения':'P — самостоятельное приложение','Распространение':'P — коммерческое','Использование':'P — внешние заказчики; внутренний пилот не подтверждён','Продуктовое семейство':'P — прикладные бизнес-приложения Platform V','Жизненный цикл':'Проектная концепция v1.1; не MVP'})
    element('PE-APP01','ApplicationComponent','ProductExit — аналитическое приложение','Не управляет транзакциями, не меняет договоры и не отключает инфраструктуру. Семь логических компонентов, не обязательные микросервисы.')
    for r in tables['components-functions.csv']:
        mechanisms=[m for m in tables['core-mechanisms.csv'] if r['component_id'] in m['components'].split(';')]
        extra={'Механизмы':';'.join(m['mechanism_id']+' '+m['name'] for m in mechanisms)}
        element(r['component_id'],'ApplicationComponent',r['name'],r['description'],dict(extra))
        element(r['function_id'],'ApplicationFunction',r['function_name'],r['description'],dict(extra))
        rel('PE-R-PART-'+r['component_id'],'Composition','PE-APP01',r['component_id'],'Логическая декомпозиция приложения')
        rel('PE-R-ASSIGN-'+r['component_id'],'Assignment',r['component_id'],r['function_id'],'Компонент выполняет функцию')
    for i,s in enumerate(['Оценка портфеля','Оптимизация сценария','Контроль эффекта'],1):
        element(f'PE-SVC{i:02}','ApplicationService',s)
        rel(f'PE-R-OFFER-{i}','Aggregation','PE-PROD01',f'PE-SVC{i:02}','Предложение включает проектный сервис')
    for i in range(1,8):rel(f'PE-R-SVC-{i}','Realization',f'PE-F{i:02}',f'PE-SVC{1 if i<=2 else 3 if i==7 else 2:02}','Функция реализует прикладной сервис')
    rel('PE-R-CAP','Realization','PE-SVC02','PE-CAP01','Оптимизация реализует способность')
    for i,g in enumerate(tables['business-requirements.csv'],1):
        rel(f'PE-R-DRIVER-{i}','Influence','PE-DRV01',g['id'],'Потребность мотивирует проектную цель')
        rel(f'PE-R-VALUE-{i}','Association',g['id'],'PE-VAL01','Цель связана с ожидаемой ценностью')
    for i in range(1,8):rel(f'PE-R-INTEREST-{i}','Association',f'PE-ST{i:02}',f'PE-BR{[1,1,2,3,3,4,6][i-1]:02}','Заинтересованность в проектной цели')
    rel('PE-R-ASSESS','Association','PE-AS01','PE-DRV01','Оценка причины проектной потребности')
    processes=['Периодический снимок и сверка','Моделирование допустимых сценариев','Сравнение с baseline и оптимизация','Комитет: утвердить версию плана','Внешнее исполнение: CRM / BSS / ERP','Подтверждение платежей владельцем','План-факт и следующий цикл']
    for i,s in enumerate(processes,1):element(f'PE-BP{i:02}','BusinessProcess',s,'Предполагаемый процесс заказчика; не существующий регламент СберТеха. Исполнение переходов вне PE.')
    for i in range(1,7):rel(f'PE-R-PROC-{i}','Triggering',f'PE-BP{i:02}',f'PE-BP{i+1:02}','Предполагаемая последовательность процесса','H')
    for i,s in enumerate(['Продуктовый комитет заказчика','Внешний исполнитель заказчика','Финансовый владелец расходов'],1):
        element(f'PE-ROLE{i:02}','BusinessRole',s,'Проектная ответственность клиента, не штатная роль СберТеха')
        rel(f'PE-R-ROLE-{i}','Assignment',f'PE-ROLE{i:02}',f'PE-BP{i+3:02}','Ответственность в предполагаемом процессе','H')
    for i,bp in [(1,1),(2,3),(3,7)]:rel(f'PE-R-SERVE-{i}','Serving',f'PE-SVC{i:02}',f'PE-BP{bp:02}','Поддержка предполагаемого клиентского процесса','H')
    datanames=['Клиентская когорта','Договор и ограничения','Коммерческое предложение клиента','Процесс заказчика','ИС заказчика','Ресурс и все потребители','CostCommitment: платёж и условия','Календарь: продление / отмена / штраф','Baseline: сохранить всё','Сценарии: preserve / migrate / merge / exit','Утверждённый поэтапный план','BenefitEvidence: факт платежей и baseline']
    for i,s in enumerate(datanames,1):element(f'PE-D{i:02}','DataObject',s,'Тип записей проектной экономической модели; не конкретный действующий актив или клиент СберТеха')
    for i in range(1,8):rel(f'PE-R-CHAIN-{i}','Association',f'PE-D{i:02}',f'PE-D{i+1:02}','Учитываемая экономическая зависимость записей; many-to-many, не универсальная причинность')
    access=[(1,1,'write'),(1,2,'write'),(2,3,'readwrite'),(2,4,'readwrite'),(2,5,'readwrite'),(2,6,'readwrite'),(4,7,'readwrite'),(5,8,'read'),(6,9,'read'),(3,10,'readwrite'),(7,11,'readwrite'),(7,12,'readwrite')]
    for f,d,mode in access:rel(f'PE-R-DATA-{f}-{d}','Access',f'PE-F{f:02}',f'PE-D{d:02}','Доступ к проектной записи: '+mode,extra={'accessType':mode})
    for i,s in enumerate(['Нет автоматической записи в договоры / production / инфраструктуру','Unknown / запрет / бюджет блокируют недопустимый план','Нет экономии до прекращения обязательства и подтверждения платежей'],1):
        element(f'PE-CON{i:02}','Constraint',s)
        rel(f'PE-R-CON-{i}','Association',f'PE-CON{i:02}','PE-APP01','Обязательное ограничение проектного приложения')
    bays=[]
    for prd,comp,reverse in [('PRD-091','PE-C01',False),('PRD-092','PE-C03',False),('PRD-059','PE-C02',False),('PRD-109','PE-C04',False),('PRD-089','PE-C07',True),('PRD-090','PE-C02',False),('PRD-031','PE-C01',False),('PRD-021','PE-C04',False),('PRD-010','PE-C07',False)]:
        k='PE-REUSE-'+prd;r=next(r for r in reuse if r['prd']==prd)
        # Association expresses proposed use across application/technology layers without inventing existing services.
        rid=rel('PE-R-INT-'+prd,'Association',k,comp,r['proposed_use']+'; интерфейс и полномочия не подтверждены','H')
        bays.append({'asis':k,'pe':comp,'relation':rid})
    cfg={'elements':elements,'relationships':relationships,'dependencies':deps,'labels':labels,'documentation':docs,'extra_properties':props,
        'requirements':reqs,'traceability':tables['traceability.csv'],'mechanisms':tables['core-mechanisms.csv'],'reuse':reuse,'bays':bays,
        'source_id':SOURCE_ID,'view_name':VIEW,'contract':load_json(PACK/'registers/view-contract.json')}
    save_json(MAT/'data.json',cfg)
    for name,data in [('elements',elements),('relationships',[{k:v for k,v in r.items() if k!='extra'} for r in relationships]),('claims',claims),('requirements',reqs),('dependencies',deps),('traceability',tables['traceability.csv']),('core-mechanisms',tables['core-mechanisms.csv']),('reuse-actual',reuse)]:save(MAT/(name+'.csv'),csv_data(data))
    save_json(OUT/'preflight.json',{'baseline_counts':inventory(CHECKPOINT)['counts'],'existing_pe':[k for k in bykey if k.startswith('PE-')],
        'ea00_uuid':bykey['EA-00'].get('id'),'ct_uuid':bykey['CT-VIEW'].get('id'),'reuse_verified':14,'documents_read':list(texts),
        'tables_read':{k:len(v) for k,v in tables.items()},'input_sha256':inputs,'package_baseline_matches_current':sha(CHECKPOINT)==load_json(PACK/'registers/baseline.json')['sha256'],
        'source_id_policy':'PE-S01..PE-S35 namespaced; incoming IDs retained in crosswalk; never overwrite existing S-*'})
    print('Prepared',len(elements),'elements,',len(relationships),'relationships; package/demos/reuse PASS')

if __name__=='__main__':main()
