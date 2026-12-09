"""Evidence-gated AS-IS specification. The 430 records are dispositions, not 430 Products."""
from collections import Counter, defaultdict
from task007_common import *
from task007_build import access_level
from inventory_model import inventory
from validate_model import validate
from backup_model import backup

MAT=ROOT/'tasks/TASK-008-materials'
OUT=ROOT/'reports/task-008'
CHECKPOINT=ROOT/'models/checkpoints/task-008-before.archimate'
AXES=['Правообладание','Самостоятельность предложения','Распространение','Использование',
      'Архитектурный тип','Продуктовое семейство','Жизненный цикл']

def main():
    OUT.mkdir(exist_ok=True,parents=True);MAT.mkdir(exist_ok=True,parents=True)
    working=ROOT/'models/sbertech.archimate';before_file=OUT/'before.json'
    accepted=load_json(ROOT/'reports/task-007/result.json')
    if not before_file.exists():
        for path,h in accepted['output_sha256'].items():
            if sha(ROOT/path)!=h:raise ValueError('TASK-007 artifact changed: '+path)
        for path,h in accepted['material_sha256'].items():
            if sha(ROOT/path)!=h:raise ValueError('TASK-007 input changed: '+path)
        if sha(working)!=accepted['working_model_sha256']:raise ValueError('Working model changed; inspect first')
        if CHECKPOINT.exists() and sha(CHECKPOINT)!=sha(working):raise ValueError('Checkpoint differs')
        save(CHECKPOINT,working.read_bytes());b=backup(working)
        preserved={p:h for p,h in accepted['output_sha256'].items() if p not in ['research/claims.csv','research/sources.csv']}
        preserved.update({p:h for p,h in load_json(ROOT/'reports/task-007/before.json')['protected'].items()})
        snap=ROOT/'backups/task-008-before'
        for name in ['research/claims.csv','research/sources.csv','AGENTS.md','ROADMAP.md','README.md']:
            save(snap/name,(ROOT/name).read_bytes())
        save_json(before_file,{'model_sha256':sha(working),'checkpoint':relative(CHECKPOINT),'backup':b,
            'protected':preserved,'old_sources':records(ROOT/'research/sources.csv'),
            'old_claims':records(ROOT/'research/claims.csv'),'task007_receipt_sha256':sha(ROOT/'reports/task-007/result.json'),
            'task_spec_sha256':sha(ROOT/'tasks/TASK-008-product-architecture.md')})
    before=load_json(before_file);inv=inventory(CHECKPOINT);save_json(OUT/'before-inventory.json',inv)
    old_by_id={}
    for r in inv['objects']:
        props={p['key']:p['value'] for p in r['properties']}
        if props.get('ID'):old_by_id[props['ID']]=r
    products=records(DEST/'products.csv');pi={r['product_id']:r for r in products}
    sources={r['source_id']:r for r in before['old_sources']};claims={r['claim_id']:r for r in before['old_claims']}
    good={r['canonical_source_id'] for r in records(ROOT/'research/task-007/source-observations.csv')
        if access_level(r['limitations'])=='reported_opened'}
    good|={r['source_id'] for r in records(ROOT/'research/task-007/source-verification.csv') if r['state']=='OPENED'}
    verified={'S-005':'Перечень ПО и условия; подтверждено название, не фактическая установка',
        'S-084':'Назначения продуктов; каталог, не внутренний ИТ-ландшафт',
        'S-341':'App Mesh 1.6.0; таблица компонентов',
        'S-513':'Flow 6.5.0; состав из шести компонентов, редакции',
        'S-385':'Corax 12.381.0; KFKA, Kafka, ZooKeeper и опциональные Schema Registry/UI',
        'S-458':'DropApp 5.0.0; различие комплекта и вариантов поставки',
        'S-643':'Кейс 2024; внутренний заявочный комплекс с 2021; не гарантия эксплуатации в 2026',
        'S-645':'Кейс QSOFT 2024; портал и интеграции, историческое состояние'}
    good|=set(verified)|{'S-085','S-089','S-095','S-079'}
    evidence=[{'source_id':sid,'url':sources[sid]['url'],'checked_at':'2026-12-09','state':'OPENED',
        'locator':note,'author':'Codex'} for sid,note in verified.items()]
    save(ROOT/'research/task-008/source-verification.csv',csv_data(evidence))
    updates=defaultdict(list)
    for r in records(DEST/'comparison-updates.csv'):updates[r['product_id']].append(r)
    def product_facts(pid):
        r=pi[pid];ids=[]
        if int(pid[4:])<=179:ids.append('CL-006-%03d'%int(pid[4:]))
        if r.get('claim_id'):ids.append(r['claim_id'])
        for u in updates[pid]:ids+=list(tokens(u['claim_ids']))
        return [claims[x] for x in dict.fromkeys(ids) if x in claims and claims[x]['status']=='F']
    def proof(pid):
        r=pi[pid];direct=tokens(r['source_ids'])&good
        fs=product_facts(pid)
        # A foreign competitor's documentation does not verify the vendor's product.
        relevant=[f for f in fs if tokens(f['source_ids'])&good and any(
            any(host in sources[s]['url'] for host in ['sbertech.ru','gitverse.ru','cnews.ru','ruward.ru'])
            for s in tokens(f['source_ids'])&good)]
        if not direct and not relevant:return None
        selected=relevant[:3] or fs[:1]
        if not selected:return None
        return sorted(direct|set().union(*(tokens(f['source_ids'])&good for f in selected))),[f['claim_id'] for f in selected]
    # Identity stays unresolved even when a name occurs in a public catalog.
    ambiguous={7,25,68,72,76,80,83,84,85,87,95,111,132,142,147,158,159,160,161,162,211,229,230,231,367,426,427,428,429,430}
    aliases={'PRD-180':'PRD-074','PRD-018':'PRD-019'}
    families={2,29,53,88,155}
    internal={163,164,165,417,418,419,420,421}
    historical={422,423,424}
    selected={r['product_id'] for r in products if proof(r['product_id']) and int(r['product_id'][4:]) not in ambiguous}
    selected|={f'PRD-{i:03}' for i in [*range(181,187),174,176,194,163,164,165,417,418,419,420,421,422]}
    selected-=set(aliases)
    # Dated cases enter a dedicated historical-evidence view, never today's confirmed installations.
    selected-={f'PRD-{i:03}' for i in [420,421]} # unnamed HR and unspecified 1C configuration remain registry-only
    types={}
    for pid in selected:
        n=int(pid[4:]);r=pi[pid];k=r['kind'].casefold()
        if n in families or n==143:t='Grouping'
        elif n in {130,131,310,312,406,407}:t='BusinessService'
        elif 'sdk' in k or 'библиотек' in k or 'bom' in k or 'пакет' in k or n in {27,82,120,121,122,123,398,402,403,404}:t='Artifact'
        elif n in {150,151,152,202,203,204,205,206,208,209,210,213,408}:t='ApplicationFunction'
        elif n in {207}:t='ApplicationInterface'
        elif n in {1,3,4,5,6,9,10,13,15,17,19,20,21,22,23,24,28,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,174,175,176,177,188,217,218,219,220,277,279,280,281} or 235<=n<=257 or 314<=n<=319:t='SystemSoftware'
        else:t='ApplicationComponent'
        types[pid]=t
    elements=[];newclaims=[];dependencies=[];crosswalk=[];deferred=[];documentation={};extra={};labels={}
    cf=list(before['old_claims'][0])
    for sid,note in verified.items():
        cid='T8F-'+sid
        row=dict(zip(cf,[cid,note,'F',sid,'','Собственная проверка указанной страницы; свидетельство источника, не независимое испытание.',
            '2026-12-09','TASK-008; указанный документ и версия','Не переносить на все редакции, реальные инсталляции и юридический статус.']))
        newclaims.append(row);claims[cid]=row
    def claim(cid,statement,premises,sids):
        premises=list(premises)+['T8F-'+s for s in sids if s in verified]
        fs=[p for p in dict.fromkeys(premises) if p in claims and claims[p]['status']=='F']
        if not fs:raise ValueError('No confirmed premise for '+cid)
        newclaims.append(dict(zip(cf,[cid,statement,'I',';'.join(sorted(set(sids))),';'.join(fs),
            'Типизация/проекция AS-IS по указанным свидетельствам; не независимое испытание и не подтверждение текущей установки.',
            '2026-12-09','TASK-008; продуктовая архитектура','Версии, права, договоры и жизненный цикл проверяются отдельно.'])))
        return cid
    def add(key,t,name,sids,premises,rationale,prd='',scope='Продуктовый портфель; не внутренняя инсталляция',axes=None):
        cid=claim('T8-'+key,rationale,premises,sids)
        row={'id':key,'type':t,'name':name,'action':'create_or_reuse','status':'I','source_ids':';'.join(sorted(set(sids))),
            'claim_ids':cid,'as_of':'2026-12-09','rationale':rationale,'architecture_state':'AS-IS','scope':scope,'prd_ids':prd}
        elements.append(row);labels[key]={'name':name,'status':'I'}
        extra[key]=axes or dict(zip(AXES,['U — отдельно от разработчика/продавца','U — не следует из реестра ПО',
            'U — условия конкретной редакции','U — внутреннее использование не установлено',t,'U — не следует из имени','U — актуальность редакции отдельно']))
        documentation[key]=rationale+'\nPRD: '+prd+'\nИсточники: '+row['source_ids']+'\nОснования: '+';'.join(premises)+'\n'
        if prd:
            for p in prd.split(';'):
                if p in pi:documentation[key]+=pi[p]['description']+'\nПаспорт: architecture/products/passports/'+p+'.md\n'
        return key
    def dep(key,obj,status='I'):
        if key not in {d['id'] for d in dependencies}:
            dependencies.append({'id':key,'xml_id':obj['id'],'type':obj['type'],'name':obj['name'],
                'reason':'Переиспользование существующего native ID без изменения прежних свойств/документации'})
            labels[key]={'name':obj['name'],'status':status}
        return key
    for key in ['ENT-001','BS-001','BS-002','BS-004','BS-005','BF-001','BF-002','BF-003','BF-005','BF-006','ST-004','ST-006','ST-012']:
        dep(key,old_by_id[key],{p['key']:p['value'] for p in old_by_id[key]['properties']}.get('Статус','I'))
    reuse_native={'PRD-114':next(o for o in inv['objects'] if o['name']=='GitVerse' and o['type']=='ApplicationComponent')}
    common_f=['CL-006-001','CL-006-010','CL-006-089'];common_s=['S-005','S-084']
    prd_map={};nature={}
    for pid in sorted(selected):
        r=pi[pid];n=int(pid[4:]);key='PA-'+pid;sids,premises=proof(pid) or (['S-513'] if 181<=n<=186 else ['S-385'] if n in {174,176} else ['S-190'] if n==194 else ['S-645'],
            ['T8F-S-513'] if 181<=n<=186 else ['T7V-006'] if n==194 else ['CL-006-089'])
        if n in {163,164,165,418,419,422}:sids=['S-645'];premises=[f['claim_id'] for f in product_facts(pid)] or ['CL-006-163']
        if n==417:sids=['S-643'];premises=[f['claim_id'] for f in product_facts(pid)]
        if pid in reuse_native:
            dep(key,reuse_native[pid]);prd_map[pid]=key
            extra[key]=dict(zip(AXES,['U — см. доказательную базу; прежние свойства сохранены','U — технический аспект, не отдельный SKU',
                'U — условия редакции отдельно','U — не доказана внутренняя инсталляция',types[pid],'Works/GitVerse; контекст, не правообладание','U — редакция/версия отдельно']))
            claim('T8-'+key,'Переиспользование GitVerse в продуктовом контексте; исходная метка вне охвата относится к прежнему контексту.',premises,sids)
            continue
        # Independent axes: no inference of use, sale, or rights from the architectural type.
        axes=dict(zip(AXES,[r.get('owner','')+'; статус: '+r.get('owner_status','U')+'; не юридическая верификация',
            'U — отдельность предложения не установлена' if n>=180 else 'U — исследовательская запись, не автоматический SKU',
            'U — лицензия/условия отдельной редакции',
            'I — внутренний кейс 2024; эксплуатация 2026 U' if n in internal|historical else 'U — внутреннее использование не установлено',
            types[pid],r.get('parent_id') or r.get('parent') or 'U — см. доказательные связи',
            'Историческое свидетельство; текущее состояние U' if n in internal|historical else r.get('lifecycle') or 'U']))
        if 124<=n<=129:axes['Правообладание']='U/I — см. rights-and-distribution.csv; витрина СберТеха не доказывает авторство';axes['Распространение']='I — предложение/дистрибуция решения группы, условия отдельно'
        if 116<=n<=123 or n in {398,399,402,403,404,411,412}:axes['Распространение']='I — опубликован открытый проект/артефакт; точная лицензия отдельно'
        if n in {422}:axes['Использование']='F — предшествующий интранет по кейсу 2024; деинсталляция U'
        scope='Внутренний/исторический кейс 2024; не подтверждение эксплуатации в 2026' if n in internal|historical else 'Продуктовый портфель / технический состав; внутренняя установка U'
        name=r['name']
        if n in internal|historical:name+=' [кейс 2024]'
        add(key,types[pid],name,sids,premises,'I: '+types[pid]+' — архитектурная типизация документированного назначения/состава; '+scope+'.',pid,scope,axes)
        prd_map[pid]=key
    for pid,target in aliases.items():
        if target in prd_map:prd_map[pid]=prd_map[target]
    # Reuse known upstream software, without asserting an internal installation from a vendor's stack.
    for name,key in [('Apache Kafka','EXT8-KAFKA'),('Kubernetes','EXT8-K8S')]:
        obj=next(o for o in inv['objects'] if o['name']==name and o['type']=='SystemSoftware');dep(key,obj)
    root=add('GRP8-PORTFOLIO','Grouping','Продуктовый портфель: исследовательский охват',common_s,common_f,
        'I — граница исследуемого каталога, не юридическая собственность и не внутренний ИТ-ландшафт.')
    theme_titles={'EA-05.2':'Platform V Works и GitVerse','EA-05.3':'AI/ML','EA-05.4':'Управление данными',
        'EA-05.5':'Synapse и интеграция','EA-05.6':'Информационная безопасность','EA-05.7':'Инфраструктура',
        'EA-05.8':'Эксплуатация и мониторинг','EA-05.9':'Low-code и прикладные решения','EA-05.10':'OSS и инженерные артефакты',
        'EA-05.11':'Решения группы и партнёров','EA-05.12':'Внутренние ИС: датированные публичные кейсы',
        'EA-05.18':'Исторические свидетельства'}
    themes=defaultdict(list)
    def theme(pid):
        n=int(pid[4:]);r=pi[pid]
        if n in historical:return 'EA-05.18'
        if n in internal:return 'EA-05.12'
        if 124<=n<=131 or 405<=n<=410:return 'EA-05.11'
        if 116<=n<=123 or 398<=n<=404 or 411<=n<=416:return 'EA-05.10'
        if n in {44,48,69,77,78,79,148,149,150,151,152,153,154,155} or 198<=n<=213:return 'EA-05.3'
        if 1<=n<=9 or 314<=n<=352:return 'EA-05.7'
        if 10<=n<=28 or 214<=n<=234:return 'EA-05.4'
        if 29<=n<=43 or 133<=n<=138 or 235<=n<=286 or 174<=n<=176:return 'EA-05.5'
        if 45<=n<=52 or n in {166,167} or 287<=n<=313:return 'EA-05.6'
        if 107<=n<=113:return 'EA-05.8'
        if 53<=n<=76 or n in {114,115,178,179,194,195,196,197}:return 'EA-05.2'
        parent=r.get('parent_id') or r.get('parent')
        if parent and parent!=pid and parent in pi:return theme(parent)
        return 'EA-05.9'
    for pid in sorted(selected):themes[theme(pid)].append(prd_map[pid])
    relationships=[];link_review=[]
    def rel(key,t,s,tgt,sids,premises,reason,origin=''):
        cid=claim('T8-'+key,reason,premises,sids)
        relationships.append({'id':key,'type':t+'Relationship','name':reason.split(':')[0][:65],
            'source_id':s,'target_id':tgt,'action':'create_or_reuse','status':'I','source_ids':';'.join(sorted(set(sids))),
            'claim_ids':cid,'as_of':'2026-12-09','rationale':reason,'architecture_state':'AS-IS',
            'scope':'Указанный документ/версия; не административная связь','research_link_id':origin})
        return key
    rel('R8-SCOPE','Association','ENT-001',root,['S-005'],['F-013'],'Исследовательский охват: каталог предложений и технических аспектов, не внутренний ландшафт')
    theme_keys={}
    for view,title in theme_titles.items():
        if not themes[view]:continue
        key='GRP8-'+view[6:];theme_keys[view]=key
        add(key,'Grouping',title,common_s,common_f,'I — аналитическая группировка по назначению; не подразделение и не принадлежность правообладателю.')
        rel('R8-GROUP-'+view[6:],'Aggregation',root,key,common_s,common_f,'Классификация: направление каталога')
    # Research links are individually retained in a disposition ledger, never blindly made into relations.
    allowed_contains={'contains_documented_component','contains_in_version_6_5','contains_or_reuses_component',
        'contains_or_offers_utility','включает','contains','contains_feature','embedded_feature'}
    allowed_integration={'documented_integration','integrates_with','documented_ui_integration','documented_transport','documented_authentication'}
    seen=set()
    for row in records(DEST/'product-links.csv'):
        left,right=row['source_product_id'],row['target_product_id'];sids=sorted(tokens(row['source_ids'])&good)
        result='registry_only';why='Исследовательский предикат не перенесён автоматически; тип/актуальность/доказательство отдельно.';rid=''
        if left in prd_map and right in prd_map and prd_map[left]!=prd_map[right] and row['status']=='F' and sids:
            if row['relation_kind'] in allowed_contains:
                # Edition is not part of every default bundle, even when the source says contains_or_offers.
                if int(right[4:]) in {318,319}:why='Вариант поставки, не часть стандартного комплекта; сохранён отдельно.'
                else:
                    result='formal_relation';t='Aggregation';why='Документированный состав: '+row.get('note','')
            elif row['relation_kind'] in allowed_integration:
                result='formal_relation';t='Association';why='Документированная структурная интеграция: '+row.get('note','')+'; направление потока/протокол не подразумевается.'
            if result=='formal_relation':
                sig=(t,prd_map[left],prd_map[right])
                if sig in seen:result='reuse_formal_relation';why='То же отношение/концы; повторное свидетельство сохранено в реестре.'
                else:
                    seen.add(sig);rid='R8-'+row['link_id']
                    premises=[x['claim_id'] for x in product_facts(left) if tokens(x['source_ids'])&set(sids)]
                    if not premises:premises=[x['claim_id'] for x in product_facts(right)]
                    if not premises:result='defer';why='Нет F-утверждения для основания связи.'
                    else:rel(rid,t,prd_map[left],prd_map[right],sids,premises,why,row['link_id'])
        link_review.append({'research_link_id':row['link_id'],'source_prd':left,'target_prd':right,
            'predicate':row['relation_kind'],'status_original':row['status'],'action':result,'relationship_id':rid,'reason':why})
    # Explicit, opened component and upstream evidence that is not safely inferred from a compatibility predicate.
    for key,t,s,tgt,sid,pre,reason in [
        ('R8-CORAX-KAFKA','Aggregation','PA-PRD-277','EXT8-KAFKA','S-385','CL-006-042','Состав KFKA 12.381.0: Apache Kafka; не все версии и не внутренняя установка'),
        ('R8-DROP-K8S','Aggregation','PA-PRD-314','EXT8-K8S','S-458','CL-006-001','Состав K8SC 5.0.0: ядро Kubernetes; технология не равна отдельному коммерческому продукту')]:
        if s in {e['id'] for e in elements}:rel(key,t,s,tgt,[sid],[pre],reason)
    # Behavioral aspects of selected products; underlying component and service are distinct aspects.
    chains=[(89,'Исполнение моделей бизнес-процессов','Автоматизация бизнес-процессов','S-513','Application'),
        (30,'Обеспечение интеграционных взаимодействий','Интеграционное взаимодействие приложений','S-341','Technology'),
        (1,'Управление контейнерными приложениями','Оркестрация контейнерных приложений','S-458','Technology'),
        (42,'Приём и доставка сообщений','Публикация и подписка на сообщения','S-385','Technology'),
        (114,'Совместная работа с кодом','Среда совместной разработки GitVerse','S-011','Application')]
    chain_keys=[]
    for n,fn,sv,sid,layer in chains:
        pid=f'PRD-{n:03}';pre=[f['claim_id'] for f in product_facts(pid)]
        fk='FN8-'+pid;sk='SVC8-'+pid
        add(fk,layer+'Function',fn,[sid],pre,'I — поведенческий аспект документированного назначения '+pi[pid]['name'],pid)
        add(sk,layer+'Service',sv,[sid],pre,'I — предоставляемое поведение '+pi[pid]['name']+'; не отдельный коммерческий SKU',pid)
        rel('R8-ASSIGN-'+pid,'Assignment',prd_map[pid],fk,[sid],pre,'Ответственность реализации: выполнение документированной функции')
        rel('R8-SVC-'+pid,'Realization',fk,sk,[sid],pre,'Реализация сервиса: документированное предоставляемое поведение')
        chain_keys.extend([prd_map[pid],fk,sk])
    # Three commercial offer aspects only, grounded in the explicit provision of rights (not the registry mirror).
    for n in [1,10,89]:
        pid=f'PRD-{n:03}';pre=[f['claim_id'] for f in product_facts(pid)]+['F-013']
        key=add('OFFER8-'+pid,'Product','Лицензионное предложение '+pi[pid]['name'],['S-005'],pre,
            'I — рыночный аспект возмездного предоставления прав на названное ПО; не отдельная внутренняя система и не фиктивный договор.',pid)
        extra[key]['Самостоятельность предложения']='I — предложение прав на именованную программу; комплект/тариф отдельно'
        extra[key]['Распространение']='I — лицензирование по опубликованным условиям, цена U'
        rel('R8-OFFER-'+pid,'Aggregation',key,'BS-001',['S-005'],['F-013'],'Состав предложения: предоставление прав использования ПО')
    # Integration with the existing enterprise architecture, not invented installations.
    rel('R8-GITVERSE-BS','Realization','SVC8-PRD-114','BS-002',['S-011'],['F-007'],'Реализация бизнес-сервиса: среда GitVerse')
    for n,bf,pre in [(1,'BF-001','F-004'),(2,'BF-002','F-007'),(3,'BF-005','F-009')]:
        title={'BF-001':'Развитие платформенного программного обеспечения','BF-002':'Предоставление среды совместной разработки','BF-005':'Техническое сопровождение программных решений'}[bf]
        cap=add(f'CAP8-{n:02}','Capability',title,common_s,[pre],'I — способность, выведенная из существующей доказательной бизнес-функции; зрелость не оценена.')
        rel(f'R8-CAP-{n:02}','Realization',bf,cap,common_s,[pre],'Реализация способности: существующая бизнес-функция')
    rel('R8-GITVERSE-INTEREST','Association','ST-006','SVC8-PRD-114',['S-011'],['F-007'],'Интерес к сервису: категория пользователей GitVerse; не формальная поставка конкретному заказчику')
    # All records have explicit independent axes, including those that remain exclusively in the registry.
    for r in products:
        pid=r['product_id'];n=int(pid[4:]);target=prd_map.get(pid,'')
        if pid in aliases and target:action='alias';reason='Документированная связь названий T7V-006/T7V-014; оба исследовательских ID сохранены, все версии не отождествлены.'
        elif target:action='reuse' if pid in reuse_native else 'historical' if n in historical else 'create';reason='Доказательное название/назначение; тип — аналитическая проекция I, не факт внутреннего использования.'
        else:action='defer' if n in ambiguous else 'registry_only';reason='Не разрешена идентичность/уровень объекта' if n in ambiguous else 'Недостаточно проверенного полного источника для самостоятельной архитектурной проекции; не доказано отсутствие решения.'
        axes=extra.get(target,dict(zip(AXES,[r.get('owner') or 'U','U','U','U — внутреннее использование не установлено','U — архитектурный объект не создан',r.get('parent_id') or r.get('parent') or 'U',r.get('lifecycle') or 'U'])))
        aspect_ids=([target]+[e['id'] for e in elements if pid in tokens(e['prd_ids']) and e['id']!=target]) if target else []
        row={'product_id':pid,'name':r['name'],'action':action,'element_ids':';'.join(aspect_ids),'native_xml_ids':'pending' if target else '',
            'reason':reason,'source_ids':r['source_ids'],'claim_ids':';'.join(f['claim_id'] for f in product_facts(pid)),**axes}
        crosswalk.append(row)
        if not target:deferred.append(row)
    # Persist exact specifications before native model creation.
    for name,data in [('elements.csv',elements),('relationships.csv',relationships),('dependencies.csv',dependencies),
        ('product-model-crosswalk.csv',crosswalk),('deferred-items.csv',deferred),('claims.csv',newclaims),('research-link-dispositions.csv',link_review)]:
        save(MAT/name,csv_data(data))
    cfg={'elements':elements,'relationships':relationships,'dependencies':dependencies,'labels':labels,
        'documentation':documentation,'extra_properties':extra,'themes':dict(themes),'theme_titles':theme_titles,
        'theme_keys':theme_keys,'prd_map':prd_map,'chain_keys':chain_keys,'checked_at':'2026-12-09'}
    save_json(MAT/'specification.json',cfg)
    save(MAT/'README.md','# TASK-008 — доказательная спецификация AS-IS\n\n'+
        '430 записей рассмотрены. Тип не означает внутреннее использование, права или самостоятельность предложения.\n'+
        'elements/relationships — исполнимая спецификация; crosswalk сохраняет PRD, deferred-items — неопределённости.\n'+
        'research-link-dispositions — отдельное решение для каждой из 439 исследовательских связей.\n'+
        'Новые объекты I; F-предпосылки — существующая доказательная база. Библиотеки/SDK не названы внутренними продуктами.\n')
    save(MAT/'decisions.md','# Решения типизации TASK-008\n\n'+
        '- Семь независимых осей сохраняются отдельно для всех 430 записей.\n'+
        '- Product только для трёх лицензионных предложений; технический аспект — отдельный объект/ID.\n'+
        '- SystemSoftware — инфраструктурные runtime/СУБД/middleware, ApplicationComponent — прикладные программы; библиотека/SDK как Artifact, функции и интерфейсы отдельно.\n'+
        '- Family — Grouping; аналитическая группировка не доказывает юридическую собственность.\n'+
        '- DPM/Orchestra R и Ocean DB/О.К.Е.А.Н. переиспользуют один технический аспект по прямым документам; исследовательские записи не удалены.\n'+
        '- Старые GitVerse/Kafka/Kubernetes переиспользуются по native ID; старые свойства не меняются. Новая доказательная проекция находится в спецификации и свойствах новых отношений/видов.\n'+
        '- Базовый Platform V (90+ продуктов) не превращается в 90+ компонентов и не меняет тип; это прежний агрегат другого охвата.\n'+
        '- Источники с фрагментами не достаточны для формального переноса связи. Название в полном каталоге подтверждает присутствие, не полный технический состав.\n'+
        '- Внутренние кейсы 2021–2024 и текущий коммерческий портфель разнесены; эксплуатация в 2026 не утверждается.\n'+
        '- Недопустимые метамоделью отношения не заменяются; остаются в отчёте.\n')
    save_json(OUT/'specification-summary.json',{'elements':len(elements),'types':dict(Counter(r['type'] for r in elements)),
        'relationships':len(relationships),'crosswalk':len(crosswalk),'actions':dict(Counter(r['action'] for r in crosswalk)),
        'deferred':len(deferred),'dependencies':len(dependencies),'claims':len(newclaims)})
    print(load_json(OUT/'specification-summary.json'))

if __name__=='__main__':main()
