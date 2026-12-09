"""Incremental continuation from the published model; no separate test/validation runs."""
from collections import Counter,defaultdict
import html
import shutil
import subprocess
from task007_common import *
from task008_spec import AXES
from backup_model import backup
from inventory_model import inventory

MAT=ROOT/'tasks/TASK-008-materials/continuation-01'
OUT=ROOT/'reports/task-008/continuation-01'
STAGE=ROOT/'.runtime/task008-continuation-01'
EXPORT=ROOT/'exports/task-008'
WORKING=ROOT/'models/sbertech.archimate'
CHECKPOINT=ROOT/'models/checkpoints/task-008-continuation-01-before.archimate'

# These are unresolved identities or lack a sufficiently defined software aspect.
KEEP={
 7:'Каталожное Kubernetes не разграничено с DropApp и внешним Kubernetes; внешний движок уже существует в модели.',
 25:'В исходном каталоге назначение Multi Data Clusters требует уточнения; границы с Data Tools не установлены.',
 68:'Не разрешена идентичность API Mock & Contract Testing / TestAPI; новый самостоятельный компонент не доказан.',
 83:'Frontend High Load: название есть, но самостоятельный программный аспект и границы не установлены.',
 84:'Frontend Std: название/исторические компоненты известны; состав самостоятельной реализации не установлен.',
 85:'Backend: слишком общее название; не доказано разграничение с существующими прикладными компонентами.',
 87:'Workflow / UI Workflow: соответствие имени и конкретной поставки не установлено.',
 95:'Document Generation / Print: не разрешено тождество именованной поставки; технический DCGN учитывается отдельно.',
 111:'Application Configuration Manager / Configuration: идентичность CFG и поставок не установлена.',
 142:'Platform V IAM / IAM SE: не создавать второй программный объект до разграничения поставок.',
 159:'Business Applications: мастер-данные — ненормализованное функциональное наименование, границы неизвестны.',
 160:'Business Applications: продуктовый каталог — не установлена самостоятельная система и пересечение с Product360.',
 161:'Business Applications: поиск — не установлено отличие от существующих Search/Index Search.',
 162:'PCP — механизм управления ресурсами; отдельное ПО/поведение/политика с определённым исполнителем не установлены.',
 409:'Анонс функции Data Tracker не доказывает её работающую реализацию; не переводить анонс в действующий AS-IS.',
 414:'Jazz Вебинар: название предложения не устанавливает отдельный runtime или проверенный комплект услуг.',
 415:'Jazz XR: название/исторические сведения не устанавливают отдельную актуальную программную реализацию.',
 420:'Неименованная кадровая ИС из кейса: самостоятельная идентичность и границы не установлены.',
 427:'Неименованная групповая платформа обучения: не установлены система, оператор и границы юридического лица.',
 429:'Юридическая запись Platform V №10975 относится по зеркалу к Сбербанку; не отдельный доказанный технический объект СберТеха.'}

def prepare():
    MAT.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True);STAGE.mkdir(parents=True,exist_ok=True)
    if not (OUT/'before.json').exists():
        backup_receipt=backup(WORKING);save(CHECKPOINT,WORKING.read_bytes())
        for source,name in [(ROOT/'reports/task-008/product-model-crosswalk.csv','before-crosswalk.csv'),
            (ROOT/'TASK-008-report.md','previous-report.md'),(ROOT/'CLAUDE-HANDOFF.md','previous-handoff.md'),
            (ROOT/'reports/task-008/published.json','previous-publication.json')]:
            save(OUT/name,source.read_bytes())
        save_json(OUT/'before.json',{'model_sha256':sha(WORKING),'backup':backup_receipt,
            'checkpoint':relative(CHECKPOINT),'counts':inventory(WORKING)['counts'],
            'authority':'Пользователь: «Продолжай перенос»; ранее — не проводить дальнейшие проверки.',
            'checks':'NOT RUN — по указанию пользователя'})
    products={r['product_id']:r for r in records(DEST/'products.csv')}
    crosswalk=records(OUT/'before-crosswalk.csv');remaining=[r for r in crosswalk if not r['element_ids']]
    claims={r['claim_id']:r for r in records(ROOT/'research/claims.csv')}
    sources={r['source_id']:r for r in records(ROOT/'research/sources.csv')}
    updates=defaultdict(list)
    for r in records(DEST/'comparison-updates.csv'):updates[r['product_id']].append(r)
    inv=inventory(WORKING);objects={};by_native={o['id']:o for o in inv['objects']}
    for o in inv['objects']:
        props={p['key']:p['value'] for p in o['properties']}
        if props.get('ID'):objects[props['ID']]=o
    original=load_json(ROOT/'tasks/TASK-008-materials/specification.json')
    for d in original['dependencies']:objects.setdefault(d['id'],by_native[d['xml_id']])
    dependencies=[{'id':k,'xml_id':o['id'],'type':o['type'],'name':o['name']} for k,o in objects.items()]
    labels={k:{'name':o['name'],'status':{p['key']:p['value'] for p in o['properties']}.get('Статус','I')} for k,o in objects.items()}
    elements=[];relationships=[];newclaims=[];docs={};extra={};decisions=[];themes=defaultdict(list)
    prd_map={r['product_id']:r['element_ids'].split(';')[0] for r in crosswalk if r['element_ids']}
    native_map={r['id']:r['xml_id'] for r in dependencies}
    def evidence(pid):
        p=products[pid];ids=[]
        if int(pid[4:])<=179:ids.append('CL-006-'+pid[4:])
        if p.get('claim_id'):ids.append(p['claim_id'])
        for u in updates[pid]:ids+=list(tokens(u['claim_ids']))
        return [x for x in dict.fromkeys(ids) if x in claims and claims[x]['status']=='F']
    def infer(pid):
        p=products[pid];n=int(pid[4:]);k=p['kind'].casefold();text=(p['name']+' '+p['description']).casefold()
        if n in {132,140,144,145,158}:return 'Grouping','Исторический набор/вариант предложения, без предположения о собственной runtime-системе.'
        if n in {139,179,383}:return 'ApplicationService','Именованный предоставляемый сервис; поставщик, договор и текущая доступность отдельно.'
        if n==115:return 'ApplicationService','Сервис соревнований, не программный движок и не отдельная лицензия.'
        if n in {150,151,152,202,203,204,206,208,209,210,212,259,381,382}:return 'ApplicationFunction','Функциональный аспект опубликованного решения; не самостоятельное коммерческое ПО.'
        if n==205:return 'ApplicationService','Предоставление агентной сессии, без выдуманной топологии/узла.'
        if n in {137,154,187,216,278,285,344,348,364,378,400,401,413} or any(x in k for x in ['sdk','библиотек','публикуемый пакет','maven bom','репозиторий']):
            return 'Artifact','Программный/документный артефакт поставки: библиотека, плагин, SDK или репозиторий; не внутренняя ИС.'
        if n in {156,157,177,188,211,222,223,224,230,231,233,234,258,261,262,263,264,265,267,269,270,271,272,273,274,275,276,282,283,284,
                 287,288,289,290,291,292,293,294,295,296,297,298,299,300,301,302,303,304,305,306,307,308,309,
                 320,321,322,323,324,325,326,327,328,329,330,331,332,333,334,335,336,337,338,339,340,341,343,345,347,349,351}:
            return 'SystemSoftware','Технический runtime/СУБД/агент/middleware в документированном составе; не факт внутренней установки.'
        return 'ApplicationComponent','Именованная программная система, утилита или прикладной модуль по описанному назначению; самостоятельность предложения U.'
    def make_claim(key,statement,premises,sids):
        cid='T8C1-'+key
        newclaims.append({'claim_id':cid,'statement':statement,'status':'I','source_ids':';'.join(sorted(set(sids))),
            'premise_claim_ids':';'.join(premises),'rationale':'Архитектурная интерпретация предоставленного исследования TASK-007; первичный источник повторно не проверялся.',
            'as_of':'2026-12-09','scope':'TASK-008; аналитическое продолжение AS-IS',
            'verification_needed':'Глубина доступа/версия — исходная карточка и source-observations; не независимый тест, не подтверждение текущей эксплуатации.'})
        return cid
    for r in remaining:
        pid=r['product_id'];n=int(pid[4:]);p=products[pid]
        # Consume complete accumulated passports; retain them, never replace by a reduced card.
        passport=(DEST/'passports'/(pid+'.md')).read_text(encoding='utf-8-sig')
        if n in KEEP:
            decisions.append({**r,'action':'defer' if n not in {409,414,415,420,427,429} else 'registry_only','reason':KEEP[n]})
            continue
        facts=evidence(pid)
        if not facts:
            decisions.append({**r,'reason':'Нет документированного F-основания в существующем реестре утверждений; не создавать факт из предположения.'});continue
        sids=sorted(tokens(p['source_ids'])|set().union(*(tokens(claims[c]['source_ids']) for c in facts[:3])))
        # Reuse an existing aspect, with the exact breadth/identity limit stated.
        reuse=None;action='reuse';reason=''
        if n==130:reuse='BS-005';reason='Существующий бизнес-сервис архитектурного консалтинга и ИТ-аудита; не создавать одноимённый дубликат.'
        if n==131:reuse='BS-004';reason='Обобщённый аспект технической поддержки; расширенный охват СУБД остаётся в паспорте, тождество всех условий не утверждается.'
        if n==168:
            o=next((x for x in inv['objects'] if x['name']=='Jenkins' and x['type']=='SystemSoftware'),None)
            if o:
                reuse='EXT8-JENKINS';objects[reuse]=o;labels[reuse]={'name':o['name'],'status':'I'}
                dependencies.append({'id':reuse,'xml_id':o['id'],'type':o['type'],'name':o['name']});native_map[reuse]=o['id']
                reason='Технология Jenkins уже есть в модели; контекст конкретного QA/релизного кейса не превращается в стек всей компании.'
        if n==367:reuse=prd_map['PRD-092'];action='alias';reason='Публичное альтернативное название Product Pricing / Dynamic Decisions; область версии/поставки ограничена, оба PRD сохранены.'
        if reuse:
            prd_map[pid]=reuse;cid=make_claim('PRD-'+pid[4:],reason,facts[:3],sids)
            decisions.append({**r,'action':action,'element_ids':reuse,'native_xml_ids':native_map.get(reuse,''),'reason':reason,
                'claim_ids':cid,'Архитектурный тип':objects[reuse]['type'] if reuse in objects else 'Существующий технический аспект'})
            continue
        t,reason=infer(pid);key='PA-'+pid
        scope='Аналитическая проекция предоставленного исследования; не подтверждённая внутренняя установка'
        historic='истор' in p['kind'].casefold() or n in {132,158,169,423,424,425,426,428}
        internal=n in {169,421,423,424,425,426,428}
        if internal:scope='Отдельный датированный внутренний/командный кейс; состояние на 2026 U'
        if n==147:scope='ИС заказчика, не внутренняя ИС СберТеха; права и границы отдельно'
        if n==430:scope='Публично описанный клиентский сервис лаборатории; инсталляция и идентичность порталов отдельно'
        name=p['name']+(' [историческое свидетельство]' if historic else '')
        cid=make_claim('PRD-'+pid[4:],reason+' '+scope,facts[:3],sids)
        row={'id':key,'type':t,'name':name,'action':'create_or_reuse','status':'I','source_ids':';'.join(sids),
            'claim_ids':cid,'as_of':'2026-12-09','rationale':reason+' '+scope,
            'architecture_state':'AS-IS','scope':scope,'prd_ids':pid}
        elements.append(row);labels[key]={'name':name,'status':'I'};prd_map[pid]=key
        axes=dict(zip(AXES,[p.get('owner') or 'U — не установлено','U — не следует из наименования/реестра',
            'U — лицензия и условия редакции отдельно',
            'I — описан отдельный исторический/командный кейс; эксплуатация 2026 U' if internal else 'U — внутреннее использование не установлено',
            t,p.get('parent_id') or p.get('parent') or 'U — не установлено',
            'Историческое свидетельство; актуальность 2026 U' if historic else p.get('lifecycle') or 'U']))
        axes['Уровень проверки']='Предоставленное исследование; прямой источник повторно не открывался, ограничения доступа сохранены'
        if n in {139,146,156,157,177,179,383,401,413}:axes['Роль в портфеле']='Внешний/партнёрский аспект по исследованию; не собственная внутренняя ИС'
        if n in {128,129,414,415,416}:axes['Роль в портфеле']='Решение группы/распространение; авторство и права не выводятся из витрины'
        if n==149:axes['Использование']='Компонент внутри DB Advisor, не доказанное использование внутри юридического лица'
        extra[key]=axes
        docs[key]=('Исследовательская запись: '+pid+'\n'+p['description']+'\n'+reason+'\n'+scope+'\n'+
            'Паспорт: architecture/products/passports/'+pid+'.md\n'+
            'Статус I — интерпретация опубликованных свидетельств; не самостоятельный SKU и не независимая техническая проверка.\n'+
            'F-предпосылки: '+';'.join(facts[:3])+'\n'+
            'Сведения об исходном паспорте сохранены, объём текста: '+str(len(passport))+' символов.')
        decision={**r,'action':'historical' if historic else 'create','element_ids':key,'native_xml_ids':'pending',
            'reason':reason+' '+scope,'source_ids':';'.join(sids),'claim_ids':cid,**{a:axes[a] for a in AXES}}
        decisions.append(decision)
        parent=p.get('parent_id') or p.get('parent')
        if internal:theme='Внутренние и командные кейсы — датированные свидетельства'
        elif historic:theme='Исторические решения и инженерное наследие'
        elif n in {128,129,139,140,141,146,147,156,157,177,179,383,401,413,416,430}:theme='Внешние технологии, решения группы и заказчиков'
        elif 71<=n<=79 or n in {115,153,154,178,189,191,192,193,197}:theme='Works, инструменты разработки и утилиты'
        elif 148<=n<=152 or 198<=n<=212:theme='AI и функциональные аспекты GitVerse'
        elif 133<=n<=138 or 258<=n<=286:theme='Synapse — runtime и модули интеграции'
        elif 287<=n<=309:theme='Компоненты информационной безопасности'
        elif 320<=n<=339:theme='Инфраструктурные компоненты и поставки'
        elif 340<=n<=357:theme='Мониторинг, конфигурация и эксплуатация'
        elif 187<=n<=188 or 214<=n<=234:theme='Данные — утилиты, библиотеки и компоненты'
        elif 360<=n<=397:theme='Low-code, прикладные модули и библиотеки'
        else:theme='Дополнительные прикладные и программные аспекты'
        themes[theme].append(key)
    all_types={r['id']:r['type'] for r in dependencies+elements}
    old_native=load_json(ROOT/'reports/task-008/native.json')
    old_research={r.get('research_link_id') for r in original['relationships'] if r['id'] not in {z['id'] for z in old_native['rejected']}}
    signatures={(r['type'],r['source_id'],r['target_id']) for r in original['relationships'] if r['id'] not in {z['id'] for z in old_native['rejected']}}
    disposition=[]
    contains={'contains_or_offers_utility','contains_documented_component','contains_or_reuses_component','contains',
        'contains_in_version_6_5','documented_component_name_in_APT_2_0','contains_module','documented_component',
        'включает компонент','включает модуль','включает','historical_contains','historical_component_context'}
    feature={'contains_feature','embedded_feature','feature_or_sdk'}
    dependencies_pred={'documented_dependency','uses_database','uses_model_service','uses_external_service','uses_model','uses_historical'}
    integration={'documented_integration','integrates_with','documented_ui_integration','documented_transport','documented_authentication','historical_integration'}
    for link in records(DEST/'product-links.csv'):
        lid=link['link_id'];left,right=link['source_product_id'],link['target_product_id'];pred=link['relation_kind']
        action='registry_only';why='Не превращать исследовательский предикат, сходство, совместимость или вариант поставки в действующую связь.';rid=''
        if lid in old_research:action='previously_modeled';why='Существующее формальное отношение сохранено.'
        elif left in prd_map and right in prd_map and prd_map[left]!=prd_map[right] and link['status']=='F':
            s,t=prd_map[left],prd_map[right];st,tt=all_types[s],all_types[t];typ=None
            if pred in contains and st==tt and st in {'SystemSoftware','ApplicationComponent','Artifact'}:typ='AggregationRelationship';why='Документированный состав/опция указанной версии; не собственность, не обязательность и не текущая установка.'
            elif pred in feature and st=='ApplicationComponent' and tt=='ApplicationFunction':typ='AssignmentRelationship';why='Документированный функциональный аспект реализующей системы; не самостоятельный продукт.'
            elif pred in feature and st=='ApplicationFunction' and tt=='ApplicationComponent':s,t=t,s;typ='AssignmentRelationship';why='Реализующая система выполняет документированную функцию; направление исправлено по смыслу embedded feature.'
            elif pred in dependencies_pred and st in {'SystemSoftware','ApplicationComponent'} and tt in {'SystemSoftware','ApplicationComponent','ApplicationService'}:
                s,t=t,s;typ='ServingRelationship';why='Документированная техническая зависимость/предоставление возможностей; границы конкретного сценария/версии.'
            elif pred in integration:typ='AssociationRelationship';why='Документированный структурный сценарий интеграции; поток, инсталляция и обязательность не утверждаются.'
            if typ:
                sig=(typ,s,t)
                if sig in signatures:action='reuse_relation';why='То же архитектурное отношение уже представлено.'
                else:
                    facts=evidence(left)+evidence(right)
                    if facts:
                        rid='R8C1-'+lid;sids=sorted(tokens(link['source_ids']));cid=make_claim(rid,why,list(dict.fromkeys(facts))[:4],sids)
                        relationships.append({'id':rid,'type':typ,'name':why.split(';')[0],'source_id':s,'target_id':t,
                            'action':'create_or_reuse','status':'I','source_ids':';'.join(sids),'claim_ids':cid,
                            'as_of':'2026-12-09','rationale':why+' Исследовательский предикат: '+pred+'. '+link.get('note',''),
                            'architecture_state':'AS-IS','scope':'Аналитическая реконструкция по исследованию TASK-007; версия/кейс ограничены',
                            'research_link_id':lid})
                        signatures.add(sig);action='proposed_formal'
        disposition.append({'research_link_id':lid,'action':action,'relationship_id':rid,'reason':why})
    views=[]
    def base(vid,title):return {'id':vid,'title':title,'width':1540,'footer':1000,'cards':[],'links':[],'notes':[],
        'warning':'Аналитический контур I по предоставленному исследованию. Источники повторно не открывались. Не подтверждённая карта внутренних установок. Права, предложение, распространение, использование, тип, семейство и жизненный цикл разделены.'}
    for i,(theme,keys) in enumerate(themes.items(),1):
        chunks=[keys[n:n+12] for n in range(0,len(keys),12)]
        for n,chunk in enumerate(chunks,1):
            v=base(f'EA-05.20-{i:02}-{n:02}',theme+f' — дополнение {n}/{len(chunks)}')
            for j,key in enumerate(chunk):v['cards'].append({'key':key,'slot':key,'rect':[35+(j%3)*510,200+(j//3)*200,460,155]})
            v['footer']=220+((len(chunk)+2)//3)*200;views.append(v)
    for start in range(0,len(relationships),5):
        chunk=relationships[start:start+5];v=base(f'EA-05.21-{start//5+1:02}','Подтверждённые в исследовании составы и зависимости — интерпретация I')
        for j,r in enumerate(chunk):
            for side,key,x in [('s',r['source_id'],35),('t',r['target_id'],1040)]:
                v['cards'].append({'key':key,'slot':r['id']+':'+side,'rect':[x,210+j*230,480,155]})
            v['links'].append({'id':r['id'],'source_slot':r['id']+':s','target_slot':r['id']+':t'})
        v['footer']=240+len(chunk)*230;views.append(v)
    cfg={'input':str(WORKING),'output':str(STAGE/'model.archimate'),'receipt':str(STAGE/'receipt.json'),
        'export_dir':str(EXPORT),'elements':elements,'relationships':relationships,'dependencies':dependencies,
        'labels':labels,'documentation':docs,'extra_properties':extra,'views':views,'checked_at':'2026-12-09','skip_validation':True}
    save_json(MAT/'specification.json',cfg);save_json(MAT/'view-plans.json',views)
    for name,data in [('elements.csv',elements),('relationships.csv',relationships),('claims.csv',newclaims),
        ('record-decisions.csv',decisions),('research-link-dispositions.csv',disposition),('dependencies.csv',dependencies)]:save(MAT/name,csv_data(data))
    save(MAT/'view-elements.csv',csv_data([{'view_id':v['id'],'element_id':key} for v in views for key in sorted({c['key'] for c in v['cards']})]))
    save(MAT/'view-relationships.csv',csv_data([{'view_id':v['id'],'relationship_id':r['id']} for v in views for r in v['links']]))
    save(ROOT/'.runtime/task008-build.json',json_data(cfg))
    print('Prepared',len(elements),'new elements,',len(relationships),'relationships,',len(views),'views; deferred',sum(not r['element_ids'] for r in decisions))
    return cfg,decisions,newclaims

def finish(cfg,decisions,newclaims):
    native=load_json(STAGE/'receipt.json')
    accepted={r['id']:r['xml_id'] for r in native['mapping']};accepted.update({r['id']:r['xml_id'] for r in cfg['dependencies']})
    rejected={r['id'] for r in native['rejected']}
    # Outcome tables are derived from actual native creation, not a declaration that all proposals succeeded.
    by_id={r['product_id']:r for r in decisions};crosswalk=records(OUT/'before-crosswalk.csv')
    for i,r in enumerate(crosswalk):
        if r['product_id'] in by_id:
            row=by_id[r['product_id']];row['native_xml_ids']=';'.join(accepted[k] for k in row['element_ids'].split(';') if k)
            crosswalk[i]=row
    save(OUT/'product-model-crosswalk.csv',csv_data(crosswalk));save(ROOT/'reports/task-008/product-model-crosswalk.csv',csv_data(crosswalk))
    deferred=[r for r in crosswalk if not r['element_ids']];save(MAT/'deferred-items.csv',csv_data(deferred))
    save(ROOT/'tasks/TASK-008-materials/deferred-items.csv',csv_data(deferred))
    # Keep the first implementation specification as history; continuation is a separate incremental specification.
    fields,old=read_csv(ROOT/'research/claims.csv');ci={r['claim_id']:r for r in old}
    for r in newclaims:
        if r['claim_id'] in ci and ci[r['claim_id']]!=r:raise ValueError('Claim collision; no overwrite')
        if r['claim_id'] not in ci:old.append(r);ci[r['claim_id']]=r
    save(ROOT/'research/claims.csv',csv_data(old,fields))
    backup_receipt=backup(WORKING);shutil.copy2(STAGE/'model.archimate',WORKING)
    counts=inventory(WORKING)['counts']
    result={'status':'PARTIAL','model_sha256':sha(WORKING),'counts':counts,
        'new_elements':len(cfg['elements']),'new_relationships':len(cfg['relationships'])-len(rejected),
        'new_views':len(cfg['views']),'mapped_prd':430-len(deferred),'remaining_prd':len(deferred),
        'actions':dict(Counter(r['action'] for r in crosswalk)),'rejected':native['rejected'],
        'checks':'NOT RUN — пользователь просил продолжать без проверок; runtime guard типов выполняется при создании отношений',
        'unit_tests':'NOT RUN','visual_review':'NOT RUN','idempotence_test':'NOT RUN',
        'backup':backup_receipt,'claims_count':len(old),'claims_added':len(newclaims),
        'previous_views':97,'created_views':[v['id'] for v in cfg['views']]}
    save_json(OUT/'published.json',result)
    save_json(ROOT/'reports/task-008/published.json',{**result,
        'iteration':'continuation-01','previous_publication':'continuation-01/previous-publication.json',
        'current_crosswalk':'product-model-crosswalk.csv'})
    # Previously rejected relationships are not silently replaced. Record this separate semantic interpretation.
    save_json(OUT/'native.json',native)
    html_rows=['<!doctype html><meta charset="utf-8"><title>TASK-008 — дополнение</title><style>body{font:16px Segoe UI;max-width:1700px;margin:auto}img{max-width:100%}section{margin:40px 0}</style><h1>TASK-008 — продолжение</h1><p>Аналитическая проекция I; не проверенная карта внутренних установок.</p><a href="index-initial.html">Первые 58 видов</a>']
    for v in cfg['views']:
        vid=html.escape(v['id']);html_rows.append(f'<section><h2>{vid} — {html.escape(v["title"])}</h2><a href="{vid}.svg">SVG</a> · <a href="{vid}.png">PNG</a><br><img loading="lazy" src="{vid}.png"></section>')
    save(EXPORT/'continuation-01.html',''.join(html_rows))
    if not (EXPORT/'index-initial.html').exists():save(EXPORT/'index-initial.html',(EXPORT/'index.html').read_bytes())
    save(EXPORT/'index.html','<!doctype html><meta charset="utf-8"><h1>TASK-008 — продуктовая архитектура</h1><p><a href="index-initial.html">Первоначальные 58 видов</a></p><p><a href="continuation-01.html">Продолжение: '+str(len(cfg['views']))+' новых видов</a></p><p>Портфель не равен внутреннему ИТ-ландшафту. Полная визуальная приёмка не проводилась.</p>')
    table=lambda heads,rs:'| '+' | '.join(heads)+' |\n| '+' | '.join(['---']*len(heads))+' |\n'+''.join('| '+' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in r)+' |\n' for r in rs)+'\n'
    report=['# TASK-008 — продолжение переноса, итерация 01\n\n'
        '**Реализовано и опубликовано, статус PARTIAL.** Продолжение от текущей модели после первых 58 видов, без отката к предыдущему TASK. '
        'Пользователь поручил продолжать перенос; указание не проводить дальнейшие проверки сохранено.\n\n',
        table(['Результат','Количество'],[(k,result[k]) for k in ['new_elements','new_relationships','new_views','mapped_prd','remaining_prd']]),
        '## Что изменилось\n\n'
        'Перенесены дополнительные документированные утилиты, runtime-модули, библиотеки, SDK, функциональные аспекты и датированные внутренние/командные кейсы. '
        'Их источник — накопленные материалы TASK-007, а не новый независимый аудит. Новые виды явно обозначены как аналитическая проекция I. '
        'Это не повышение уровня проверки первоисточников и не подтверждение текущего использования в СберТехе.\n\n',
        table(['Архитектурный тип новых объектов','Количество'],Counter(r['type'] for r in cfg['elements']).items()),
        'Правообладание, самостоятельность предложения, распространение, использование, тип, семейство и жизненный цикл сохранены раздельно. '
        'Внутренний компонент хранения DB Advisor не назван внутренней ИС предприятия. Решения группы и заказные системы отделены. '
        'Для услуг консалтинга/поддержки и технологии Jenkins переиспользованы существующие объекты. '
        'Dynamic Decisions сопоставлен с уже представленным аспектом Product Pricing с ограничением по наименованию/версии, не всем бинарным поставкам.\n\n'
        '## Остаток\n\n',table(['PRD','Название','Конкретная причина'],[(r['product_id'],r['name'],r['reason']) for r in deferred]),
        'Исследовательские записи не удалены. Реестровые и спорные имена, анонсы и неименованные системы не превращены в фиктивные работающие продукты.\n\n'
        '## Артефакты\n\n'
        '- [Дополнительные PNG/SVG](exports/task-008/continuation-01.html) и [общая галерея](exports/task-008/index.html).\n'
        '- [Рабочая модель](models/sbertech.archimate), [новый checkpoint](models/checkpoints/task-008-continuation-01-before.archimate).\n'
        '- [Актуальный crosswalk всех 430 PRD](reports/task-008/product-model-crosswalk.csv).\n'
        '- Спецификации/решения: tasks/TASK-008-materials/continuation-01/.\n'
        '- Квитанции выполнения: reports/task-008/continuation-01/.\n\n'
        '## Проверки и пределы\n\n'
        'Новые тесты, отдельная структурная/метаданных проверка, проверка идемпотентности и визуальный просмотр — **NOT RUN по указанию пользователя**. '
        'Встроенное ограничение типов при создании отношений в jArchi не допускает записать запрещённую связь; отклонения сохраняются в native.json. '
        'Прежние PASS относятся к первой итерации и не выданы за приёмку продолжения. '
        'Повторные открытия первичных источников не проводились; ограничения доступа из исследовательских пакетов сохраняются.\n\n',
        table(['Отклонённое отношение','Причина'],[(r['id'],r['reason']) for r in native['rejected']]) if native['rejected'] else 'Отклонений встроенного ограничения типов при создании новых отношений нет.\n\n',
        '## Воспроизведение\n\n`python -X utf8 scripts/task008_continue.py` — при исключительном редактировании модели. '
        'Скрипт использует текущую рабочую модель, устойчивые ключи и существующий jArchi-адаптер; '
        'коллизии метаданных не перезаписываются. Проверка повторного запуска не выполнялась. '
        'Первоначальная спецификация TASK-008 сохранена отдельно; не запускать task008_finish.py как продолжение.\n\n'
        'TO-BE, Gap Analysis, новые продукты и следующий этап не начинались.\n']
    save(ROOT/'TASK-008-continuation-01-report.md',''.join(report))
    base_report=(OUT/'previous-report.md').read_text(encoding='utf-8-sig')
    save(ROOT/'TASK-008-report.md','# TASK-008 — актуальное состояние после продолжения\n\n'
        f'Перенос продолжен: **{result["mapped_prd"]} из 430 PRD имеют архитектурное соответствие**, {len(deferred)} остаются в реестре/отложены. '
        f'Текущая модель: {counts["elements"]} элементов, {counts["relationships"]} отношений, {counts["views"]} видов. '
        f'Итерация 01 добавила {len(cfg["elements"])} элементов, {result["new_relationships"]} отношений и {len(cfg["views"])} видов. '
        'Статус PARTIAL; дальнейшие проверки не проводились по указанию пользователя.\n\n'
        '[Подробный отчёт продолжения](TASK-008-continuation-01-report.md) · [Актуальный crosswalk](reports/task-008/product-model-crosswalk.csv) · '
        '[Галерея](exports/task-008/index.html).\n\n## Исторический отчёт первой публикации\n\n'+base_report)
    # Keep history in documents; put current figures first.
    for name in ['README.md','ROADMAP.md']:
        p=ROOT/name;txt=p.read_text(encoding='utf-8-sig');save(p,
            '# Продолжение TASK-008 — актуальный результат\n\n'+
            f'{result["mapped_prd"]}/430 PRD имеют соответствие; {len(deferred)} отложены/в реестре. '+
            f'Модель: {counts["elements"]} элементов, {counts["relationships"]} отношений, {counts["views"]} видов. '+
            'Статус PARTIAL, новые проверки не проводились. См. TASK-008-continuation-01-report.md и exports/task-008/index.html.\n\n## Предыдущие записи\n\n'+txt)
    p=ROOT/'AGENTS.md';txt=p.read_text(encoding='utf-8-sig');start=txt.index('Текущий этап —');end=txt.index('\n\nПравообладание',start)
    save(p,txt[:start]+f'Текущий этап — TASK-008, продолжение 01. Модель содержит {counts["elements"]} элементов, {counts["relationships"]} отношений, {counts["views"]} видов. '
        f'{result["mapped_prd"]} из 430 исследовательских записей имеют архитектурный аспект; {len(deferred)} оставлены в реестре/отложены. '
        'Результат PARTIAL. Продолжение выполнено без новых тестов/проверок/визуального просмотра по указанию пользователя. '
        'Текущие решения — tasks/TASK-008-materials/continuation-01/, фактический crosswalk — reports/task-008/product-model-crosswalk.csv. '
        'Новый checkpoint — models/checkpoints/task-008-continuation-01-before.archimate. Предыдущие результаты и виды не предназначены для перезаписи; '
        'подробности — TASK-008-continuation-01-report.md. Не применять старую финализацию к новой модели.'+txt[end:])
    save(ROOT/'CLAUDE-HANDOFF.md','# Актуализация после продолжения TASK-008\n\n'+
        f'Состояние изменилось: {result["mapped_prd"]}/430 PRD имеют соответствие, осталось {len(deferred)}. '+
        f'Модель: {counts["elements"]} элементов, {counts["relationships"]} отношений, {counts["views"]} видов. '+
        'Читать сначала TASK-008-continuation-01-report.md, актуальный crosswalk и AGENTS.md. '
        'Новые проверки/визуальная приёмка не выполнялись. Старые числа 204/226 ниже относятся к первой передаче.\n\n## Историческая передача\n\n'+(OUT/'previous-handoff.md').read_text(encoding='utf-8-sig'))
    print(json.dumps({k:result[k] for k in ['status','new_elements','new_relationships','new_views','mapped_prd','remaining_prd','counts']},ensure_ascii=False))

def main():
    cfg,decisions,newclaims=prepare()
    command=[shutil.which('pwsh') or shutil.which('powershell'),'-NoProfile','-File',str(ROOT/'scripts/archi-cli.ps1'),
        '--script.runScript',str(ROOT/'scripts/task008_model.ajs'),'--abortOnException']
    run=subprocess.run(command,cwd=ROOT,capture_output=True,encoding='utf-8',errors='replace')
    save(OUT/'native-build.log',run.stdout+'\n'+run.stderr)
    if 'TASK008_BUILD_OK' not in run.stdout:raise RuntimeError('Native build did not complete: '+run.stdout[-1600:]+run.stderr[-1000:])
    finish(cfg,decisions,newclaims)

if __name__=='__main__':main()
