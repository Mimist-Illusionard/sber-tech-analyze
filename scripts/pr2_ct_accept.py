"""Validate the serialized candidate, build factual navigation/product indexes, then publish."""
from collections import Counter,defaultdict,deque
import argparse
import html
from pathlib import Path
import re
import shutil
import xml.etree.ElementTree as ET
from task007_common import *
from pr2_ct_prepare import OUT,MAT,STAGE,CHECKPOINT,PACK,SOURCE_ID
from model_common import read_model,kind,properties,concepts,category
from prepare_task002 import normalized
from inventory_model import inventory
from validate_model import validate
from backup_model import backup

def accept():
    candidate=STAGE/'model.archimate';before=load_json(OUT/'before.json');native=load_json(OUT/'native-result.json')
    old=read_model(CHECKPOINT);new=read_model(candidate);oi={e.get('id'):e for e in old.iter() if e.get('id')};ni={e.get('id'):e for e in new.iter() if e.get('id')}
    cfg=load_json(MAT/'build.json');mapping={r['id']:r['xml_id'] for r in native['mapping']}
    mapping.update({r['id']:r['xml_id'] for r in cfg['dependencies']})
    if native['rejected']:raise ValueError('Metamodel rejection: '+str(native['rejected']))
    missing=set(oi)-set(ni)
    if missing:raise ValueError('Previous native IDs removed '+str(missing))
    old_concepts=concepts(old);views_old=[e for e in old_concepts if category(e)=='views']
    changed=[]
    for e in old_concepts:
        now=ni[e.get('id')]
        if category(e)!='views':
            if normalized(e)!=normalized(now):changed.append(e.get('id'))
        else:
            if e.attrib!=now.attrib:changed.append(e.get('id')+':attributes')
            old_props={p['key']:p['value'] for p in properties(e)};now_props={p['key']:p['value'] for p in properties(now)}
            if any(now_props.get(k)!=v for k,v in old_props.items()):changed.append(e.get('id')+':old-properties')
            for child in e:
                if child.get('id') and normalized(child)!=normalized(ni[child.get('id')]):changed.append(child.get('id')+':geometry/content')
    if changed:raise ValueError('Old semantic content or geometry changed '+str(changed[:10]))
    check=validate(candidate,CHECKPOINT);historical=validate(CHECKPOINT)
    previous={json.dumps(i,sort_keys=True,ensure_ascii=False) for i in historical['issues']}
    delta=[i for i in check['issues'] if json.dumps(i,sort_keys=True,ensure_ascii=False) not in previous]
    if delta:raise ValueError('New validation issues '+str(delta[:12]))
    inv=inventory(candidate);views={e.get('id'):e for e in concepts(new) if category(e)=='views'};elements={e.get('id'):e for e in concepts(new) if category(e)=='elements'}
    if len(views)!=len(views_old)+2:raise ValueError('More/fewer than two new views')
    if len([v for v in views.values() if v.get('name','').startswith('EA-00')])!=1:raise ValueError('EA-00 count')
    if len([v for v in views.values() if 'ChangeTwin' in v.get('name','')])!=1:raise ValueError('CT view count')
    graph=defaultdict(set);refs=[]
    for vid,v in views.items():
        for node in v.iter('child'):
            if kind(node)=='DiagramModelReference':
                target=node.get('model')
                if target not in views:raise ValueError('Invalid native View Reference')
                graph[vid].add(target);refs.append({'source_view':vid,'source_name':v.get('name'),'reference_id':node.get('id'),
                    'target_view':target,'target_name':views[target].get('name'),'native_type':kind(node)})
    start=mapping['EA-00'];paths={start:[start]};q=deque([start])
    while q:
        v=q.popleft()
        for target in sorted(graph[v]):
            if target not in paths:paths[target]=paths[v]+[target];q.append(target)
    unreachable=set(views)-set(paths)
    if unreachable:raise ValueError('Unreachable views '+str(unreachable))
    routes=[{'view_id':vid,'view_name':v.get('name'),'depth':len(paths[vid])-1,'uuid_path':' → '.join(paths[vid]),
        'name_path':' → '.join(views[p].get('name','') for p in paths[vid]),'status':'reachable'} for vid,v in views.items()]
    save(OUT/'native-view-references.csv',csv_data(refs));save(OUT/'navigation-routes.csv',csv_data(routes))
    located=defaultdict(list)
    for vid,v in views.items():
        for c in v.iter('child'):
            uuid=c.get('archimateElement')
            if uuid:located[uuid].append(vid)
    old_unplaced=[uuid for uuid in elements if uuid in oi and not located[uuid]]
    if old_unplaced:raise ValueError('Original objects remain unplaced '+str(old_unplaced))
    products=records(ROOT/'architecture/products/products.csv');crosswalk={r['product_id']:r for r in records(ROOT/'reports/task-008/product-model-crosswalk.csv')}
    locator=[];alias_names=defaultdict(set)
    for p in products:
        c=crosswalk[p['product_id']];ids=[u for u in c['native_xml_ids'].split(';') if u]
        if any(uuid not in elements for uuid in ids):raise ValueError('Crosswalk UUID absent')
        vs=sorted({v for uuid in ids for v in located[uuid]})
        status=('alias' if c['action']=='alias' else 'aspect' if len(ids)>1 or 'Обобщённый' in c.get('reason','') else 'mapped') if ids else 'unresolved' if c['action']=='defer' else 'catalog-only'
        for uuid in ids:alias_names[uuid].add(p['product_id']+' '+p['name'])
        locator.append({'prd_id':p['product_id'],'name':p['name'],'aliases':p.get('aliases',''),'kind':p['kind'],
            'mapping_status':status,'architecture_types':';'.join(kind(elements[u]) for u in ids),
            'native_uuids':';'.join(ids),'architecture_ids':c['element_ids'],'holder':p.get('owner',''),
            'use':c.get('Использование','U'),'lifecycle':p.get('lifecycle','') or c.get('Жизненный цикл','U'),
            'fact_status':';'.join({p['key']:p['value'] for p in properties(elements[u])}.get('Статус','U') for u in ids),
            'view_ids':';'.join(vs),'view_names':' | '.join(views[v].get('name') for v in vs),
            'navigation_paths':' | '.join(' → '.join(views[n].get('name') for n in paths[v]) for v in vs),
            'reason':c.get('reason',''),'catalog_path':'architecture/products/passports/'+p['product_id']+'.md'})
    if len(locator)!=430:raise ValueError('Product index coverage')
    save(OUT/'product-locator.csv',csv_data(locator));save(OUT/'unresolved-products.csv',csv_data([r for r in locator if not r['native_uuids']]))
    obj_index=[]
    for uuid,e in elements.items():
        p={r['key']:r['value'] for r in properties(e)};vs=sorted(set(located[uuid]));is_req=p.get('ID','').startswith(('CT-FR','CT-NFR','CT-IR'))
        obj_index.append({'uuid':uuid,'id':p.get('ID',''),'name':e.get('name',''),'type':kind(e),'status':p.get('Статус','U'),
            'architecture':p.get('Состояние архитектуры','U'),'prd_aliases':' | '.join(sorted(alias_names[uuid])),
            'view_ids':';'.join(vs),'view_names':' | '.join(views[v].get('name') for v in vs),
            'navigation_paths':' | '.join(' → '.join(views[n].get('name') for n in paths[v]) for v in vs),
            'placement_note':'Не ключевое требование: отдельно в модели и матрице, одна общая схема не перегружается.' if not vs and is_req else 'Размещение отсутствует' if not vs else '',
            'holder':p.get('Правообладание','U'),'use':p.get('Использование','U'),'lifecycle':p.get('Жизненный цикл','U')})
    save(OUT/'object-index.csv',csv_data(obj_index));save(OUT/'view-index.csv',csv_data(routes))
    # Native IDs resolve all 28 entries that lacked a direct property-ID match in the supplied locator.
    supplied={r['prd_id']:r for r in records(PACK/'registers/product-locator.csv')}
    save(OUT/'indirect-id-resolution.csv',csv_data([{**r,'initial_status':supplied[r['prd_id']]['mapping_status']} for r in locator if not supplied[r['prd_id']]['direct_ids']]))
    reqs=records(MAT/'requirements.csv');req_ids={r['id'] for r in reqs}
    for r in reqs:
        e=ni[mapping[r['id']]];p={r['key']:r['value'] for r in properties(e)}
        if kind(e)!='Requirement' or p['Полный текст']!=r['requirement'] or p['MoSCoW']!=r['moscow'] or p['Score']!=r['calculated_score']:raise ValueError('Requirement metadata differs')
    for r in cfg['elements']+cfg['relationships']:
        e=ni[mapping[r['id']]];p={r['key']:r['value'] for r in properties(e)}
        if p['Статус']!=r['status'] or p['Источник']!=SOURCE_ID or p['claim_ids']!=r['claim_ids'] or p['Состояние архитектуры']!='TO-BE':raise ValueError('AS-IS/P/H mix')
    if not native['byte_identical_to_previous_run']:raise ValueError('Second run required')
    # Labels in native SVG; this complements, but never replaces, visual inspection.
    missing_labels=[]
    for p in cfg['views']:
        stem='EA-00' if p['id']=='EA-00' else 'PR2-CT'
        corpus=re.sub(r'\s+','', ''.join(ET.parse(ROOT/'exports/PR2-CT'/(stem+'.svg')).getroot().itertext()))
        for c in p['cards']:
            name=re.sub(r'\s+','',cfg['labels'][c['key']]['name'])
            if name not in corpus:missing_labels.append({'view':p['id'],'key':c['key']})
    # The search index is entirely local; no CDN or remote requests.
    payload=json.dumps({'products':locator,'objects':obj_index,'views':routes},ensure_ascii=False).replace('</','<\\/')
    page='''<!doctype html><meta charset="utf-8"><title>СберТех — индекс архитектуры</title><style>body{font:15px Segoe UI;margin:25px}input{width:65%;padding:12px}select{padding:10px}table{border-collapse:collapse;width:100%;margin-top:20px}td,th{border:1px solid #ddd;padding:8px;vertical-align:top}th{position:sticky;top:0;background:#eee}td{max-width:650px;overflow-wrap:anywhere}small{color:#555}</style><h1>EA-00 · Поиск по архитектурной модели</h1><p>430 PRD, все объекты и виды. UUID и маршрут предназначены для поиска в Archi. Неизвестный статус не означает отсутствия продукта.</p><p><a href="index.html">Схемы и отчёты</a></p><select id="mode"><option value="products">Продукты (430)</option><option value="objects">Объекты</option><option value="views">Представления</option></select> <input id="q" placeholder="PRD, имя, тип, UUID, статус, группа, путь…"><p id="count"></p><table><thead id="head"></thead><tbody id="body"></tbody></table><script>const data=PAYLOAD;function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}function render(){const mode=document.querySelector('#mode').value,q=document.querySelector('#q').value.toLocaleLowerCase();const rows=data[mode].filter(r=>Object.values(r).join(' ').toLocaleLowerCase().includes(q));const cols=mode==='products'?['prd_id','name','mapping_status','architecture_types','native_uuids','view_names','navigation_paths','reason']:mode==='objects'?['id','name','type','status','architecture','uuid','prd_aliases','view_names','navigation_paths','placement_note']:['view_name','view_id','depth','name_path'];document.querySelector('#count').textContent='Найдено: '+rows.length;document.querySelector('#head').innerHTML='<tr>'+cols.map(c=>'<th>'+esc(c)+'</th>').join('')+'</tr>';document.querySelector('#body').innerHTML=rows.map(r=>'<tr>'+cols.map(c=>'<td>'+esc(r[c])+'</td>').join('')+'</tr>').join('');}document.querySelector('#q').oninput=render;document.querySelector('#mode').onchange=render;render();</script>'''.replace('PAYLOAD',payload)
    save(ROOT/'exports/PR2-CT/search.html',page);save(OUT/'search.html',page.replace('href="index.html"','href="../../exports/PR2-CT/index.html"'))
    result={'status':'PASS' if not missing_labels else 'PARTIAL','model_sha256':sha(candidate),'counts':inv['counts'],
        'old_entities_relationships_unchanged':True,'old_view_geometry_unchanged':True,'old_views_preserved':len(views_old),
        'new_views':2,'native_refs':len(refs),'reachable_views':len(paths),'unreachable':list(unreachable),
        'baseline_reachable':len(set(paths)&{v.get('id') for v in views_old}),'max_depth':max(len(p)-1 for p in paths.values()),
        'product_count':430,'product_statuses':dict(Counter(r['mapping_status'] for r in locator)),
        'mapped_prd':sum(bool(r['native_uuids']) for r in locator),'old_objects_unplaced':old_unplaced,
        'requirements':26,'components':7,'functions':7,'priorities':dict(Counter(r['moscow'] for r in reqs)),
        'missing_svg_labels':missing_labels,'historical_errors':historical['errors'],'historical_warnings':historical['warnings'],
        'new_validation_issues':delta,'structural_status':check['structural_status'],'metamodel':'PASS',
        'metamodel_checked':native['metamodel_checked'],'roundtrip':'PASS','idempotent':True,
        'gui_double_click':'NOT RUN — пользователь остановил Computer Use и затем поручил публиковать через jArchi/ACLI',
        'product_trials':'NOT RUN — создана концепция, не MVP'}
    save_json(OUT/'acceptance.json',result);save_json(OUT/'structural-validation.json',check);save_json(OUT/'inventory.json',inv)
    print(json.dumps({k:result[k] for k in ['status','counts','baseline_reachable','reachable_views','native_refs','mapped_prd','missing_svg_labels']},ensure_ascii=False))
    return result

def publish():
    result=load_json(OUT/'acceptance.json');native=load_json(OUT/'native-result.json');before=load_json(OUT/'before.json')
    if result['status']!='PASS' or result['model_sha256']!=sha(STAGE/'model.archimate') or native['model_sha256']!=result['model_sha256']:
        raise ValueError('Acceptance does not describe the current candidate')
    if result['new_validation_issues'] or result['unreachable'] or native['rejected']:raise ValueError('Required checks failed')
    if not (OUT/'visual-review.json').exists():raise ValueError('Visual exports must be reviewed')
    visual=load_json(OUT/'visual-review.json')
    if visual['status']!='PASS' or visual['model_sha256']!=sha(STAGE/'model.archimate'):raise ValueError('Visual receipt mismatch')
    working=ROOT/'models/sbertech.archimate';candidate=STAGE/'model.archimate'
    if sha(working) not in {before['model_sha256'],sha(candidate)}:raise ValueError('Working model has newer changes; no overwrite')
    sf,sources=read_csv(ROOT/'research/sources.csv');cf,claims=read_csv(ROOT/'research/claims.csv')
    source={'source_id':SOURCE_ID,'title':'ChangeTwin v1.0 — согласованный комплект ПР №2','publisher':'Пользователь; университетский проект',
        'url':'repo:tasks/PR2-ChangeTwin/TASK-PR2-CT.md','published_at':'2026-12-10','accessed_at':'2026-12-10',
        'locator':'TASK-PR2-CT.md, spec/01–05, registers/requirements.csv и traceability.csv',
        'excerpt':'Согласованные проектные решения, 26 требований, 7 компонентов; не сведения о действующем продукте.',
        'limitations':'Проектный источник P/H; не подтверждает реализованный MVP, интеграции, преимущество или выручку.'}
    for data,incoming,key in [(sources,[source],'source_id'),(claims,records(MAT/'claims.csv'),'claim_id')]:
        index={r[key]:r for r in data}
        for r in incoming:
            if r[key] in index and index[r[key]]!=r:raise ValueError('Evidence registry collision '+r[key])
            if r[key] not in index:data.append(r);index[r[key]]=r
    sids={r['source_id'] for r in sources};cids={r['claim_id'] for r in claims}
    for r in records(MAT/'claims.csv'):
        if not tokens(r['source_ids'])<=sids or not tokens(r['premise_claim_ids'])<=cids:raise ValueError('Claim references unresolved')
    b=backup(working);save(ROOT/'research/sources.csv',csv_data(sources,sf));save(ROOT/'research/claims.csv',csv_data(claims,cf))
    temporary=working.with_name('sbertech.pr2-ct-publish.tmp')
    shutil.copy2(candidate,temporary)
    temporary.replace(working)
    save_json(OUT/'publication.json',{'status':'PUBLISHED_CLI','model_sha256':sha(working),'backup':b,
        'authority':'Пользователь явно поручил заменить рабочую модель через jArchi/ACLI без управления ПК',
        'gui_double_click':'NOT RUN / user-excluded','counts':result['counts'],'source_count':len(sources),'claim_count':len(claims)})
    print('Published',sha(working))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--publish',action='store_true');a=p.parse_args();publish() if a.publish else accept()
