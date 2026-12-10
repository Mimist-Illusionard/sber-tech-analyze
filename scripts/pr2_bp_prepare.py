"""Prepare BidPortfolio v1.0 from the approved package; preserve all previous work."""
from collections import Counter
from decimal import Decimal
import subprocess,sys,os
from task007_common import *
from model_common import read_model,properties,kind
from inventory_model import inventory
from backup_model import backup

PACK=ROOT/'tasks/PR2-BidPortfolio';OUT=ROOT/'reports/PR2-BP';MAT=OUT/'specification'
STAGE=ROOT/'.runtime/pr2-bp';CHECKPOINT=ROOT/'models/checkpoints/pr2-bp-before.archimate'
SOURCE_ID='PR2-BidPortfolio-v1.0';VIEW='TO-BE. PR2-BP. BidPortfolio — оптимизация коммерческих обязательств'

def main():
    for p in [PACK,OUT,MAT,STAGE]:p.mkdir(parents=True,exist_ok=True)
    kit=['README.md','TASK-PR2-BP.md','VALIDATION.md','validate_package.py']
    kit+=['spec/'+n for n in ['01-product-concept.md','02-optimization-economics.md','03-archimate-view.md','04-requirements-quality.md','05-comparison-sources.md']]
    kit+=['registers/'+n for n in ['baseline.json','business-requirements.csv','comparison.csv','components-functions.csv','core-mechanisms.csv','requirements.csv','reuse-existing.csv','sources.csv','traceability.csv','view-contract.json']]
    kit+=['examples/'+n for n in ['optimize_demo.py','commitment_gate_demo.py','expected-results.json','gate-expected-results.json']]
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
    if any(k not in bykey for k in ['EA-00','CT-VIEW','PE-VIEW']):raise ValueError('EA-00/CT prerequisite missing')
    save_json(OUT/'before-inventory.json',inventory(CHECKPOINT))
    checks=[]
    for script in ['examples/optimize_demo.py','examples/commitment_gate_demo.py','validate_package.py']:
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
        k='BP-REUSE-'+r['prd'];deps.append({'id':k,'xml_id':r['archi_id'],'type':r['type'],'name':r['name']})
        labels[k]={'name':r['name'],'status':p.get('Статус','U')};reuse.append({**r,'key':k,'verification':'PASS'})
    deps.append({'id':'EA-00','xml_id':bykey['EA-00'].get('id'),'type':'ArchimateDiagramModel','name':bykey['EA-00'].get('name')})
    elements=[];relationships=[];docs={};props={};claims=[]
    def claim(k,text,status):
        cid='BP-CL-'+k
        claims.append({'claim_id':cid,'statement':text,'status':status,'source_ids':SOURCE_ID,'premise_claim_ids':'',
            'rationale':'Согласованное проектное решение BidPortfolio v1.0; не факт эксплуатации или доказанное преимущество',
            'as_of':'2026-12-10','scope':'BidPortfolio v1.0 / TO-BE / '+k,
            'verification_needed':'Реализация и пилот; интеграции требуют проверки API и полномочий'})
        return cid
    def element(k,t,name,doc='',extra=None):
        # A product-specific module is not PE/CT's equally named module.
        # Keep the approved base label while qualifying native identity by product.
        if t in {'ApplicationComponent','ApplicationFunction','ApplicationService'} and k!='BP-APP01':
            extra={**(extra or {}),'Согласованное название':name}
            name='BidPortfolio::'+name
        elements.append({'id':k,'type':t,'name':name,'action':'create_or_update','status':'P','source_ids':SOURCE_ID,
            'claim_ids':claim(k,name,'P'),'as_of':'2026-12-10','rationale':doc or 'Согласованная концепция BidPortfolio v1.0',
            'architecture_state':'TO-BE','scope':'Предполагаемая система поддержки решений, не AS-IS СберТеха'})
        labels[k]={'name':name,'status':'P'};docs[k]=doc or name;props[k]=extra or {};props[k]['Редакция']='1.0'
        return k
    def rel(k,t,s,d,name,status='P',extra=None):
        row={'id':k,'type':t+'Relationship','name':name,'source_id':s,'target_id':d,'status':status,'source_ids':SOURCE_ID,
            'claim_ids':claim(k,name,status),'as_of':'2026-12-10','rationale':name+'; проектная связь, не действующая интеграция',
            'architecture_state':'TO-BE','scope':'BidPortfolio v1.0'}
        if extra:row['extra']=extra
        relationships.append(row);return k
    stakeholders=['CCO — коммерческие решения','CFO — прибыль и ликвидность','COO — выполнимость обязательств','PMO — действующие и будущие проекты','Продажи — потенциальные контракты','Ресурсный менеджер — компетенции и резервы','Юрист — допустимость обязательств','Заказчик — надёжность исполнения']
    for i,name in enumerate(stakeholders,1):element(f'BP-ST{i:02}','Stakeholder',name,'Проектная категория заинтересованности заказчика; не подразделение СберТеха')
    element('BP-DRV01','Driver','Конфликт продаж и возможностей исполнения')
    element('BP-AS01','Assessment','Одинаковая средняя загрузка ≠ одинаковый совместный риск','Модельное основание концепции; не измеренный факт конкретного предприятия')
    element('BP-VAL01','Value','Прибыльный выполнимый портфель коммерческих обязательств')
    element('BP-CAP01','Capability','Согласованный выбор возможностей, резервов и финансирования')
    for r in tables['business-requirements.csv']:element(r['id'],'Goal',r['requirement'],extra={'Заинтересованные стороны':r['stakeholder']})
    reqs=[]
    short={'BP-FR02':'Действующие и условные обязательства сохраняются','BP-FR05':'Совместные вероятности и интервалы','BP-FR06':'Совместные исходы и стресс-сценарии','BP-FR07':'Прибыль и ликвидность по периодам','BP-FR08':'Ресурсы, договоры и лимит риска','BP-FR09':'Совместный выбор заявок и резервов','BP-FR11':'Gate перед подачей: версия и фиксация','BP-NFR04':'Unknown / timeout: ограничения и статус','BP-FR14':'Разрешённые варианты коммерческих условий'}
    for r in tables['requirements.csv']:
        score=sum(Decimal(r[k])*w for k,w in zip(['value_25','core_20','safety_20','innovation_15','dependency_10','stakeholder_10'],[25,20,20,15,10,10]))/100
        if score!=Decimal(r['score']):raise ValueError('Score mismatch')
        row={**r,'calculated_score':str(score)};reqs.append(row)
        extra={**r,'Полный текст':r['requirement'],'MoSCoW':r['moscow'],'Score':str(score),'Весовая оценка':str(score),'Критерий приёмки':r['acceptance'],
            'Связь с BR/функциями':r['business_requirements']+' / '+r['functions'],'Источник требования':SOURCE_ID}
        element(r['id'],'Requirement',r['id']+' · '+r['moscow']+' · '+short.get(r['id'],r['requirement']),r['requirement']+'\nОбоснование: '+r['rationale']+'\nПриёмка: '+r['acceptance'],extra)
        for g in r['business_requirements'].split(';'):rel('BP-R-REQGOAL-'+r['id']+'-'+g,'Realization',r['id'],g,'Требование реализует бизнес-цель')
        for f in r['functions'].split(';'):rel('BP-R-TRACE-'+f+'-'+r['id'],'Realization',f,r['id'],'Функция реализует требование; критерий в свойствах')
    element('BP-PROD01','Product','Platform V BidPortfolio — коммерческое предложение','Проект приложения; возможна редакция for Works. Спрос, продажа, отдельная поставка и реестр ПО не подтверждены',
        {'Правообладание':'P — предполагается СберТех','Самостоятельность предложения':'P — самостоятельное приложение / возможный модуль Works','Распространение':'P — коммерческое','Использование':'P — заказчики; внутренний пилот не подтверждён','Продуктовое семейство':'P — Platform V / возможная редакция for Works','Жизненный цикл':'Проектная концепция v1.0; не MVP'})
    element('BP-APP01','ApplicationComponent','BidPortfolio — система поддержки коммерческих решений','Не CRM, ERP, ЭТП или новый планировщик задач; не подаёт заявки автоматически и не меняет договоры. Семь логических компонентов, допустим модульный монолит.')
    for r in tables['components-functions.csv']:
        mechanisms=[m for m in tables['core-mechanisms.csv'] if r['component_id'] in m['components'].split(';')]
        extra={'Механизмы':';'.join(m['mechanism_id']+' '+m['name'] for m in mechanisms)}
        element(r['component_id'],'ApplicationComponent',r['name'],r['description'],dict(extra))
        element(r['function_id'],'ApplicationFunction',r['function_name'],r['description'],dict(extra))
        rel('BP-R-PART-'+r['component_id'],'Composition','BP-APP01',r['component_id'],'Логическая декомпозиция приложения')
        rel('BP-R-ASSIGN-'+r['component_id'],'Assignment',r['component_id'],r['function_id'],'Компонент выполняет функцию')
    for i,s in enumerate(['Оценка коммерческих возможностей','Оптимизация портфеля','Контроль принятия обязательств'],1):
        element(f'BP-SVC{i:02}','ApplicationService',s)
        rel(f'BP-R-OFFER-{i}','Aggregation','BP-PROD01',f'BP-SVC{i:02}','Предложение включает проектный сервис')
    for i in range(1,8):rel(f'BP-R-SVC-{i}','Realization',f'BP-F{i:02}',f'BP-SVC{1 if i<=4 else 3 if i==7 else 2:02}','Функция реализует прикладной сервис')
    rel('BP-R-CAP','Realization','BP-SVC02','BP-CAP01','Оптимизация реализует способность')
    for i,g in enumerate(tables['business-requirements.csv'],1):
        rel(f'BP-R-DRIVER-{i}','Influence','BP-DRV01',g['id'],'Потребность мотивирует проектную цель')
        rel(f'BP-R-VALUE-{i}','Association',g['id'],'BP-VAL01','Цель связана с ожидаемой ценностью')
    for i in range(1,9):rel(f'BP-R-INTEREST-{i}','Association',f'BP-ST{i:02}',f'BP-BR{[1,3,2,2,5,4,5,2][i-1]:02}','Заинтересованность в проектной цели')
    rel('BP-R-ASSESS','Association','BP-AS01','BP-DRV01','Оценка основания проектной потребности')
    processes=['Квалификация и снимок входов','Оценка качества и возможностей','Совместные сценарии / оптимизация','Человек утверждает допустимый вариант','Commitment Gate перед подачей','Внешняя подача / переговоры','Сверка результата / план-факт']
    for i,name in enumerate(processes,1):element(f'BP-BP{i:02}','BusinessProcess',name,'Предполагаемый процесс заказчика; не регламент СберТеха. Подача внешняя; утверждённые обязательства нельзя удалить ради оптимума.')
    for i in range(1,7):rel(f'BP-R-PROC-{i}','Triggering',f'BP-BP{i:02}',f'BP-BP{i+1:02}','Предполагаемая последовательность при выполнении условий','H')
    for i,name in enumerate(['CCO / COO / CFO и юридическое согласование','Уполномоченный оператор gate','Внешний отправитель заявки'],1):
        element(f'BP-ROLE{i:02}','BusinessRole',name,'Проектная ответственность заказчика, не штатная роль СберТеха')
        rel(f'BP-R-ROLE-{i}','Assignment',f'BP-ROLE{i:02}',f'BP-BP{i+3:02}','Ответственность в предполагаемом процессе','H')
    for i,bp in [(1,2),(2,3),(3,5)]:rel(f'BP-R-SERVE-{i}','Serving',f'BP-SVC{i:02}',f'BP-BP{bp:02}','Поддержка предполагаемого клиентского процесса','H')
    datanames=['Opportunity: потенциальный контракт','OfferVariant: разрешённые условия','ProbabilityModel: зависимости / интервалы','Scenario: совместные исходы','Commitment: действующие и условные обязательства','ResourceCalendar: роли и доступность','Reserve: стоимость до исхода','CashFlow: прибыль и ликвидность','ConstraintSet: договоры / ресурсы / риск','Decision: утверждение и статус расчёта','Outcome: факт / unknown / сверка','Snapshot: версия входов и seed']
    for i,name in enumerate(datanames,1):element(f'BP-D{i:02}','DataObject',name,'Тип записей проектной модели; не конкретные реальные данные СберТеха или заказчика')
    for i,j in [(1,2),(2,3),(3,4),(5,6),(6,7),(7,8),(9,10),(10,11),(11,12)]:rel(f'BP-R-CHAIN-{i}-{j}','Association',f'BP-D{i:02}',f'BP-D{j:02}','Связь проектных записей; ограничения и версии проверяются отдельно')
    access=[(1,1,'readwrite'),(1,2,'readwrite'),(3,3,'readwrite'),(3,4,'readwrite'),(2,5,'readwrite'),(2,6,'read'),(2,7,'readwrite'),(4,8,'readwrite'),(5,9,'read'),(7,10,'readwrite'),(7,11,'readwrite'),(7,12,'read'),(7,5,'readwrite'),(7,7,'readwrite')]
    for f,d,mode in access:rel(f'BP-R-DATA-{f}-{d}','Access',f'BP-F{f:02}',f'BP-D{d:02}','Доступ к проектной записи: '+mode,extra={'accessType':mode})
    for i in range(3,7):rel(f'BP-R-FLOW-{i}','Flow',f'BP-F{i:02}',f'BP-F{i+1:02}','Передача сценария, финансовой оценки, допустимости или рекомендации')
    for i,name in enumerate(['Не нарушать действующие обязательства и ликвидность','Резерв до исхода стоит денег; unknown не разрешает освобождение','Человек утверждает; внешнее исполнение; нет автоматической подачи'],1):
        element(f'BP-CON{i:02}','Constraint',name)
        rel(f'BP-R-CON-{i}','Association',f'BP-CON{i:02}','BP-APP01','Обязательное ограничение приложения')
    bays=[]
    for prd,comp in [('PRD-064','BP-C02'),('PRD-091','BP-C01'),('PRD-092','BP-C04'),('PRD-089','BP-C07'),('PRD-090','BP-C02'),('PRD-031','BP-C01'),('PRD-045','BP-C07'),('PRD-049','BP-C07'),('PRD-010','BP-C02')]:
        key='BP-REUSE-'+prd;r=next(r for r in reuse if r['prd']==prd)
        rid=rel('BP-R-INT-'+prd,'Association',key,comp,r['proposed_use']+'; интерфейс и полномочия не подтверждены','H')
        bays.append({'asis':key,'bp':comp,'relation':rid})
    cfg={'elements':elements,'relationships':relationships,'dependencies':deps,'labels':labels,'documentation':docs,'extra_properties':props,
        'requirements':reqs,'traceability':tables['traceability.csv'],'mechanisms':tables['core-mechanisms.csv'],'reuse':reuse,'bays':bays,
        'source_id':SOURCE_ID,'view_name':VIEW,'contract':load_json(PACK/'registers/view-contract.json')}
    save_json(MAT/'data.json',cfg)
    for name,data in [('elements',elements),('relationships',[{k:v for k,v in r.items() if k!='extra'} for r in relationships]),('claims',claims),('requirements',reqs),('dependencies',deps),('traceability',tables['traceability.csv']),('core-mechanisms',tables['core-mechanisms.csv']),('reuse-actual',reuse)]:save(MAT/(name+'.csv'),csv_data(data))
    save_json(OUT/'preflight.json',{'baseline_counts':inventory(CHECKPOINT)['counts'],'existing_bp':[k for k in bykey if k.startswith('BP-')],
        'ea00_uuid':bykey['EA-00'].get('id'),'ct_uuid':bykey['CT-VIEW'].get('id'),'pe_uuid':bykey['PE-VIEW'].get('id'),'reuse_verified':12,'documents_read':list(texts),
        'tables_read':{k:len(v) for k,v in tables.items()},'input_sha256':inputs,'package_baseline_matches_current':sha(CHECKPOINT)==load_json(PACK/'registers/baseline.json')['sha256'],
        'source_id_policy':'Keep supplied BP-S01..BP-S25 unchanged; collision-check existing database; explicit identity crosswalk'})
    print('Prepared',len(elements),'elements,',len(relationships),'relationships; package/demos/reuse PASS')

if __name__=='__main__':main()
