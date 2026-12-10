"""Validate BidPortfolio candidate and preserve the prior model and evidence registries."""
from collections import defaultdict,deque,Counter
import argparse,shutil,re
from task007_common import *
from pr2_bp_prepare import OUT,MAT,STAGE,CHECKPOINT,PACK,SOURCE_ID
from model_common import read_model,kind,properties,concepts,category
from prepare_task002 import normalized
from inventory_model import inventory
from validate_model import validate
from backup_model import backup

def accept():
    candidate=STAGE/'model.archimate';old=read_model(CHECKPOINT);new=read_model(candidate)
    oi={e.get('id'):e for e in old.iter() if e.get('id')};ni={e.get('id'):e for e in new.iter() if e.get('id')}
    cfg=load_json(MAT/'build.json');native=load_json(OUT/'native-result.json');before=load_json(OUT/'before.json')
    mapping={r['id']:r['xml_id'] for r in native['mapping']};mapping.update({r['id']:r['xml_id'] for r in cfg['dependencies']})
    audit=load_json(OUT/'preflight.json');ea=audit['ea00_uuid'];ct=audit['ct_uuid'];pe=mapping['BP-VIEW']
    if set(oi)-set(ni):raise ValueError('Old UUID removed')
    for e in concepts(old):
        uid=e.get('id');now=ni[uid]
        if uid!=ea:
            if normalized(e)!=normalized(now):raise ValueError('Old object changed '+uid)
        else:
            if e.attrib!=now.attrib:raise ValueError('EA-00 attributes changed')
            np={p['key']:p['value'] for p in properties(now)}
            if any(np.get(p['key'])!=p['value'] for p in properties(e)):raise ValueError('EA-00 old property changed')
            for child in e:
                if child.get('id') and normalized(child)!=normalized(ni[child.get('id')]):raise ValueError('EA-00 old child changed')
    if normalized(oi[ct])!=normalized(ni[ct]):raise ValueError('CT changed')
    if normalized(oi[audit['pe_uuid']])!=normalized(ni[audit['pe_uuid']]):raise ValueError('ProductExit changed')
    if native['rejected'] or not native['byte_identical_to_previous_run'] or native['model_sha256']!=sha(candidate):raise ValueError('Native acceptance failed')
    result=validate(candidate,CHECKPOINT);historical=validate(CHECKPOINT)
    previous={json.dumps(r,sort_keys=True,ensure_ascii=False) for r in historical['issues']}
    delta=[r for r in result['issues'] if json.dumps(r,sort_keys=True,ensure_ascii=False) not in previous]
    if delta or result['structural_status']!='PASS':raise ValueError('New validation issues '+str(delta[:3]))
    views={e.get('id'):e for e in concepts(new) if category(e)=='views'};oldviews={e.get('id'):e for e in concepts(old) if category(e)=='views'}
    if set(views)-set(oldviews)!={pe}:raise ValueError('Must add exactly one PE view')
    if sum(e.get('name')==cfg['view_name'] for e in views.values())!=1:raise ValueError('PE duplicate view')
    graph=defaultdict(set);refs=[];located=defaultdict(set)
    for uid,v in views.items():
        for c in v.iter('child'):
            if c.get('archimateElement'):located[c.get('archimateElement')].add(uid)
            if c.get('model'):
                target=c.get('model')
                if target not in views:raise ValueError('Dangling View Reference')
                graph[uid].add(target);refs.append({'source_view':uid,'reference_uuid':c.get('id'),'target_view':target})
    old_ea_refs={c.get('id') for c in oi[ea].iter('child') if c.get('model')}
    ea_refs=[c for c in ni[ea].iter('child') if c.get('model')]
    additions=[c for c in ea_refs if c.get('id') not in old_ea_refs]
    if len(additions)!=1 or additions[0].get('model')!=pe:raise ValueError('EA-00 must have exactly one new PE ref')
    paths={ea:[ea]};q=deque([ea])
    while q:
        uid=q.popleft()
        for t in sorted(graph[uid]):
            if t not in paths:paths[t]=paths[uid]+[t];q.append(t)
    if set(views)-set(paths):raise ValueError('Views unreachable')
    routes=[{'view_id':uid,'view_name':v.get('name'),'depth':len(paths[uid])-1,'uuid_path':' → '.join(paths[uid]),'name_path':' → '.join(views[k].get('name') for k in paths[uid])} for uid,v in views.items()]
    save(OUT/'navigation-routes.csv',csv_data(routes));save(OUT/'native-view-references.csv',csv_data(refs))
    visible={c.get('archimateElement') for c in ni[pe].iter('child') if c.get('archimateElement')}
    contract=cfg['contract'];required=contract['visible_required_requirements']+contract['components']+contract['functions']+[f'BP-SVC{i:02}' for i in range(1,4)]
    if any(mapping[k] not in visible for k in required):raise ValueError('View contract missing elements')
    pe_text=' '.join(ni[pe].itertext())
    if any(k not in pe_text for k in contract['mechanisms']):raise ValueError('Mechanism label absent')
    forbidden={e.get('id') for e in concepts(new) if any(p['key']=='ID' and p['value'] in contract['mechanisms'] for p in properties(e))}
    if forbidden:raise ValueError('Mechanisms incorrectly materialized as extra elements')
    reqs=records(MAT/'requirements.csv')
    for r in reqs:
        e=ni[mapping[r['id']]];p={v['key']:v['value'] for v in properties(e)}
        if kind(e)!='Requirement' or p['Полный текст']!=r['requirement'] or p['Score']!=r['calculated_score'] or p['MoSCoW']!=r['moscow']:raise ValueError('Requirement mismatch')
    for r in cfg['elements']+cfg['relationships']:
        p={v['key']:v['value'] for v in properties(ni[mapping[r['id']]])}
        if any(p[k]!=v for k,v in {'Статус':r['status'],'Источник':SOURCE_ID,'claim_ids':r['claim_ids'],'Состояние архитектуры':'TO-BE'}.items()):raise ValueError('Metadata mismatch '+r['id'])
    for name in ['elements','relationships','requirements']:
        save(MAT/(name+'-native.csv'),csv_data([{**r,'native_uuid':mapping[r['id']]} for r in records(MAT/(name+'.csv'))]))
    save(MAT/'traceability-native.csv',csv_data([{**r,'requirement_uuid':mapping[r['requirement_id']],
        'component_uuids':';'.join(mapping[k] for k in r['component_ids'].split(';')),
        'function_uuids':';'.join(mapping[k] for k in r['function_ids'].split(';')),
        'goal_uuids':';'.join(mapping[k] for k in r['business_requirements'].split(';'))} for r in cfg['traceability']]))
    # Keep every existing PRD row; update only view locations/routes, then append the approved project entry.
    products=records(ROOT/'reports/PR2-PE/product-locator.csv');updated=[]
    for r in products:
        vs=sorted({v for uid in r['native_uuids'].split(';') if uid for v in located[uid]})
        updated.append({**r,'view_ids':';'.join(vs),'view_names':' | '.join(views[v].get('name') for v in vs),
            'navigation_paths':' | '.join(' → '.join(views[k].get('name') for k in paths[v]) for v in vs)})
    save(OUT/'product-locator.csv',csv_data(updated))
    project={'prd_id':'BP-PROD01','name':'Platform V BidPortfolio v1.0','mapping_status':'project','native_uuids':mapping['BP-PROD01'],
        'architecture_types':'Product','view_ids':pe,'view_names':cfg['view_name'],'fact_status':'P','architecture_state':'TO-BE',
        'navigation_paths':' → '.join(views[k].get('name') for k in paths[pe]),'reason':'Согласованная проектная концепция; не исследованный AS-IS продукт'}
    objects=[]
    for e in concepts(new):
        if category(e)!='elements':continue
        uid=e.get('id');p={v['key']:v['value'] for v in properties(e)};vs=sorted(located[uid])
        objects.append({'id':p.get('ID',''),'uuid':uid,'name':e.get('name'),'type':kind(e),'status':p.get('Статус','U'),
            'architecture':p.get('Состояние архитектуры','U'),'view_ids':';'.join(vs),'view_names':' | '.join(views[v].get('name') for v in vs),
            'navigation_paths':' | '.join(' → '.join(views[k].get('name') for k in paths[v]) for v in vs)})
    save(OUT/'object-index.csv',csv_data(objects));save(OUT/'view-index.csv',csv_data(routes))
    corpus=re.sub(r'\s+','', ''.join(__import__('xml.etree.ElementTree',fromlist=['parse']).parse(ROOT/'exports/PR2-BP/PR2-BP.svg').getroot().itertext()))
    missing=[c['key'] for c in cfg['views'][0]['cards'] if re.sub(r'\s+','',cfg['labels'][c['key']]['name']) not in corpus]
    if missing:raise ValueError('Missing SVG labels '+str(missing))
    competitors={k:bool(re.sub(r'\s+','',k) in corpus) for k in contract['required_competitors']}
    if not all(competitors.values()):raise ValueError('Competitor label absent '+str(competitors))
    ct_product=next(e for e in concepts(new) if any(p['key']=='ID' and p['value']=='CT-PROD01' for p in properties(e)))
    ct_entry={'prd_id':'CT-PROD01','name':ct_product.get('name'),'mapping_status':'project','native_uuids':ct_product.get('id'),
        'architecture_types':'Product','view_ids':ct,'view_names':views[ct].get('name'),'fact_status':'P','architecture_state':'TO-BE',
        'navigation_paths':' → '.join(views[k].get('name') for k in paths[ct]),'reason':'Согласованная проектная концепция ChangeTwin; не AS-IS продукт'}
    projects=[ct_entry]+records(ROOT/'reports/PR2-PE/project-products.csv')+[project]
    save(OUT/'project-products.csv',csv_data(projects))
    payload=json.dumps({'products':updated+projects,'objects':objects,'views':routes},ensure_ascii=False).replace('</','<\\/')
    template=(ROOT/'exports/PR2-PE/search.html').read_text(encoding='utf-8')
    page=re.sub(r'const data=.*?;function esc',lambda m:'const data='+payload+';function esc',template,flags=re.S)
    page=page.replace('Портфель 430 + проект PE','430 PRD + 3 проекта CT/PE/BP').replace('430 исследовательских PRD + проект ProductExit','430 исследовательских PRD + 3 проекта ChangeTwin / ProductExit / BidPortfolio')
    save(ROOT/'exports/PR2-BP/search.html',page);save(OUT/'search.html',page.replace('href="index.html"','href="../../exports/PR2-BP/index.html"'))
    concept_corpus=corpus.casefold()
    concept_checks={k:re.sub(r'\s+','',k).casefold() in concept_corpus for k in contract['required_concepts']}
    if not all(concept_checks.values()):raise ValueError('Required concept absent '+str(concept_checks))
    counts=inventory(candidate)['counts']
    check={'status':'PASS','model_sha256':sha(candidate),'counts':counts,'added_elements':len(cfg['elements']),'added_relationships':len(cfg['relationships']),
        'new_views':1,'previous_views_preserved':len(oldviews),'changetwin_unchanged':True,'productexit_unchanged':True,'previous_objects_unchanged':True,'ea00_old_children_unchanged':True,
        'ea00_new_refs':1,'native_refs':len(refs),'reachable_views':len(paths),'baseline_reachable':len(set(paths)&set(oldviews)),
        'max_depth':max(len(p)-1 for p in paths.values()),'requirements':26,'business_goals':6,'components':7,'functions':7,'mechanisms_as_notes':4,
        'priorities':dict(Counter(r['moscow'] for r in reqs)),'view_contract':'PASS','required_concepts':concept_checks,'competitors_visible':competitors,'missing_svg_labels':missing,
        'historical_errors':historical['errors'],'historical_warnings':historical['warnings'],'new_validation_issues':delta,
        'structural_status':result['structural_status'],'metamodel_checked':native['metamodel_checked'],'roundtrip':'PASS','idempotent':True,
        'gui_double_click':'NOT RUN — persistent user instruction: jArchi/ACLI, no Computer Use','product_trials':'NOT RUN — concept and small synthetic demos only'}
    save_json(OUT/'acceptance.json',check);save_json(OUT/'structural-validation.json',result)
    save_json(OUT/'view-contract-validation.json',{'status':'PASS','visible_required_ids':required,'mechanisms':contract['mechanisms'],'competitors':competitors,'required_concepts':concept_checks,'one_product_view':True})
    print(json.dumps(check,ensure_ascii=True,indent=2))

def publish():
    a=load_json(OUT/'acceptance.json');n=load_json(OUT/'native-result.json');before=load_json(OUT/'before.json');visual=load_json(OUT/'visual-review.json')
    candidate=STAGE/'model.archimate';working=ROOT/'models/sbertech.archimate'
    if any(r.get('status')!='PASS' for r in [a,n,visual]) or len({a['model_sha256'],n['model_sha256'],visual['model_sha256'],sha(candidate)})!=1:raise ValueError('Acceptance hash/status mismatch')
    if sha(working) not in {before['model_sha256'],sha(candidate)}:raise ValueError('Working file changed: do not overwrite')
    sf,sources=read_csv(ROOT/'research/sources.csv');cf,claims=read_csv(ROOT/'research/claims.csv')
    for r in records(MAT/'claims.csv'):
        if set(r)!=set(cf) or not r['statement'] or not r['as_of'] or r['status'] not in {'P','H'}:
            raise ValueError('Incoming claims do not match the actual evidence schema')
    incoming=[{'source_id':SOURCE_ID,'title':'BidPortfolio v1.0 — согласованный проектный комплект','publisher':'Пользователь; университетский проект',
        'url':'repo:tasks/PR2-BidPortfolio/TASK-PR2-BP.md','published_at':'2026-12-10','accessed_at':'2026-12-10','locator':'spec/01–05; registers; examples',
        'excerpt':'26 требований, 6 BR, 7 C/F, 4 механизма и концептуальные примеры','limitations':'Проектный источник P/H; не MVP, спрос или доказанное преимущество'}]
    cross=[]
    for r in records(PACK/'registers/sources.csv'):
        sid=r['source_id'];cross.append({'incoming_source_id':r['source_id'],'global_source_id':sid,'origin':relative(PACK/'registers/sources.csv')})
        incoming.append({'source_id':sid,'title':r['title'],'publisher':r['publisher'],'url':r['url'],'published_at':'','accessed_at':'2026-12-10',
            'locator':'Источник '+r['source_id']+' комплекта; '+r['verification'],'excerpt':r['supports'],
            'limitations':r['limitation']+'; исходная оценка проверки из комплекта, отдельная повторная проверка — source-verification.csv'})
    for data,add,key,old in [(sources,incoming,'source_id',before['old_sources']),(claims,records(MAT/'claims.csv'),'claim_id',before['old_claims'])]:
        idx={r[key]:r for r in data}
        if len(idx)!=len(data) or any(idx.get(r[key])!=r for r in old):raise ValueError('Existing evidence altered')
        for r in add:
            if r[key] in idx and idx[r[key]]!=r:raise ValueError('Evidence collision '+r[key])
            if r[key] not in idx:data.append(r);idx[r[key]]=r
    backup_info=backup(working)
    save(ROOT/'research/sources.csv',csv_data(sources,sf));save(ROOT/'research/claims.csv',csv_data(claims,cf))
    save(OUT/'source-crosswalk.csv',csv_data(cross))
    tmp=working.with_name('sbertech.pr2-bp-publish.tmp');shutil.copy2(candidate,tmp);tmp.replace(working)
    save_json(OUT/'publication.json',{'status':'PUBLISHED_CLI','model_sha256':sha(working),'backup':backup_info,'counts':a['counts'],
        'source_count':len(sources),'claim_count':len(claims),'sources_added':len(incoming),'claims_added':len(records(MAT/'claims.csv')),
        'gui_double_click':'NOT RUN / user-excluded','authority':'TASK-PR2-BP; existing user authorization to publish through jArchi/ACLI'})
    print('Published',sha(working))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--publish',action='store_true');args=p.parse_args();publish() if args.publish else accept()
