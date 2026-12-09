"""Exact TASK-005 organization build through jArchi/ACLI, with protected history."""
from collections import defaultdict, Counter
import json
from pathlib import Path
import shutil
import subprocess
import uuid
from model_common import ROOT, REQUIRED, concepts, digest, kind, properties, read_model, write_json
from backup_model import backup
from inventory_model import inventory
from validate_model import validate
from prepare_task002 import EXPECTED, normalized
from task002_build import rows, save_csv
from task003_build import merge_accumulative, split
from task004_build import strict_merge, catalog_index, verify_view_composition

MATERIALS=ROOT/'tasks/TASK-005-materials'
TITLES={'EA-04':'Контур предприятия и опубликованные подразделения',
 'EA-04.1':'Высшее руководство','EA-04.2':'Производственные дивизионы и управления',
 'EA-04.3':'Коммерческое и операционное управление','EA-04.4':'Продуктовые центры и команды',
 'EA-04.5':'Кибербезопасность, ИИ и открытые технологии','EA-04.6':'Организация, функции и мотивация',
 'EA-04.7':'Гипотезы организационной координации [H]'}

def documentation(data):
    docs={}
    for r in data['leadership.csv']:
        if r['action']!='create_or_reuse':continue
        docs[r['id']]='\n'.join(['Должность по реестру: '+r['role'],'Носитель роли по публичному свидетельству: '+r['holder'],
            'Временной контекст: '+r['time_context'],'Источники: '+r['source_ids'],'Утверждения: '+r['claim_ids'],
            r['notes'],'F означает факт публикации, а не гарантию непрерывного пребывания в должности.',
            'Полномочия и административное подчинение не установлены.'])
    for r in data['organization-units.csv']:
        if r['action']!='create_or_reuse':continue
        lines=['Организационный объект по реестру: '+r['name'],'Категория: '+r['kind'],
               'Публичный временной контекст: '+r['time_context'],'Текущее состояние: '+r['current_state'],
               'Источники: '+r['source_ids'],'Утверждения: '+r['claim_ids'],r['notes'],
               'Прямое административное подчинение и численность не установлены.']
        for t in data['tribes.csv']:
            if t['unit_id']==r['id']:lines.extend(['Упомянутый трайб: '+t['name']+'; руководитель: '+t['leader'],t['notes']])
        docs[r['id']]='\n'.join(lines)
    return docs

def view_plans(data):
    ee=defaultdict(set);er=defaultdict(set)
    for r in data['view-elements.csv']:ee[r['view_id']].add(r['element_id'])
    for r in data['view-relationships.csv']:er[r['view_id']].add(r['relationship_id'])
    rels={r['id']:r for r in data['relationships.csv']}
    plans={k:{'id':k,'title':v,'width':3000,'footer':1600,'cards':[],'notes':[],'links':[],
        'warning':'Повторные карточки с одним ID — один объект. Функциональные и мотивационные связи I не являются RACI.'} for k,v in TITLES.items()}
    def card(p,slot,key,x,y,w=600,h=170):p['cards'].append({'slot':slot,'key':key,'rect':[x,y,w,h]});return slot
    def note(p,slot,text,x,y,w,h=70):p['notes'].append({'slot':slot,'text':text,'rect':[x,y,w,h],'size':13})
    def link(p,r,s,t,route=None):
        item={'id':r['id'],'source_slot':s,'target_slot':t}
        if route is not None:item['route']=route
        p['links'].append(item)
    def relation(p,s,t):return next(r for r in rels.values() if r['id'] in er[p['id']] and r['source_id']==s and r['target_id']==t)
    def triple(p,role,unit,x,y):
        ent=card(p,role+':ent','ENT-001',x,y+30,350,130)
        rs=card(p,role,role,x+650,y,650,190)
        us=card(p,unit,unit,x+1630,y,650,190)
        link(p,relation(p,'ENT-001',role),ent,rs)
        link(p,relation(p,role,unit),rs,us)
        agg=next((r for r in rels.values() if r['id'] in er[p['id']] and r['source_id']=='ENT-001' and r['target_id']==unit),None)
        if agg:link(p,agg,ent,us,[[x+175,y-65],[x+1955,y-65]])
    # Root above three thematic rows; explicit aggregation, no semantic nesting.
    p=plans['EA-04'];p['width']=4700;p['footer']=2950
    root=card(p,'root','ENT-001',1800,160,650,160)
    note(p,'explanation','Опубликованные названия включены в исследуемый контур. Принадлежность предприятию не означает прямой отчётности гендиректору.',30,350,4000,65)
    groups=[('Производство',list(range(5,13)),550),('Клиентская и коммерческая деятельность',[1,3,4,13,14],1500),('Обеспечивающие направления',[2,17,19,20],2450)]
    for title,ids,base in groups:
        note(p,'group:'+title,title,30,base-110,780,55)
        for j,i in enumerate(ids):
            key=f'ORG-{i:03}';col=j%4;row=j//4;x=40+col*1050;y=base+row*420
            target=card(p,key,key,x,y,850,170);r=relation(p,'ENT-001',key)
            corridor=4300+len(p['links'])*18
            link(p,r,root,target,[[corridor,240],[corridor,y-35],[x+425,y-35]])
    # Top roles with their holders, isolated repeated enterprise cards.
    p=plans['EA-04.1'];p['width']=4650;p['footer']=2600
    for i in range(1,12):
        col=(i-1)//6;row=(i-1)%6;x=40+col*2330;y=230+row*370;key=f'OROLE-{i:03}'
        ent=card(p,key+':ent','ENT-001',x,y+30,350,130)
        role=card(p,key,key,x+620,y,650,190);link(p,relation(p,'ENT-001',key),ent,role)
        assoc=next((r for r in rels.values() if r['id'] in er[p['id']] and r['source_id']==key and r['target_id'].startswith('ORG-')),None)
        if assoc:
            unit=card(p,key+':unit',assoc['target_id'],x+1630,y,620,190);link(p,assoc,role,unit)
    # Eight production pairs, two columns of four rows. Registry tribes stay in docs.
    p=plans['EA-04.2'];p['width']=4690;p['footer']=1930
    note(p,'context','Трайбы указаны в документации подразделений. Совпадение руководителя не доказывает тождество состава трайба и управления.',30,145,4550,55)
    for i in range(8):triple(p,f'OROLE-{12+i:03}',f'ORG-{5+i:03}',40+(i//4)*2350,300+(i%4)*390)
    # Commercial roles: unassigned Samsonova is kept without inferred unit link.
    p=plans['EA-04.3'];p['width']=2400;p['footer']=1430
    note(p,'alias','OROLE-021 — только alias в реестре. Должности Матвея Ульянычева и Полины Самсоновой не отождествлены; полномочия не выведены из рейтингов.',30,145,2300,85)
    triple(p,'OROLE-020','ORG-013',40,330)
    ent=card(p,'samsonova:ent','ENT-001',40,730,350,130)
    role=card(p,'samsonova','OROLE-025',690,700,650,190);link(p,relation(p,'ENT-001','OROLE-025'),ent,role)
    a=card(p,'development:role','OROLE-004',690,1060,650,190)
    b=card(p,'development:unit','ORG-014',1670,1060,650,190);link(p,relation(p,'OROLE-004','ORG-014'),a,b)
    p=plans['EA-04.4'];p['width']=2400;p['footer']=1560
    note(p,'context','Центры и команды — Business Actor, должности — Business Role. Исторические и отложенные объекты остаются только в реестрах.',30,145,2300,65)
    for j,(role,unit) in enumerate([(22,15),(23,16),(24,22)]):triple(p,f'OROLE-{role:03}',f'ORG-{unit:03}',40,320+j*390)
    # Only the single relation prescribed for this view. Other actors remain unconnected.
    p=plans['EA-04.5'];p['width']=3000;p['footer']=1320
    note(p,'context','Пять объектов, одна заданная связь. Подчинённость OSPO, ИИ-хаба и лаборатории не установлена; ИИ-команда ORG-021 отложена.',30,145,2900,70)
    ent=card(p,'enterprise','ENT-001',40,350,650,170)
    team=card(p,'cyberteam','ORG-018',1150,350,700,170);link(p,relation(p,'ENT-001','ORG-018'),ent,team)
    for j,key in enumerate(['ORG-017','ORG-019','ORG-020']):card(p,key,key,40+j*1000,850,850,190)
    note(p,'unlinked','Ниже — самостоятельные опубликованные объекты; отсутствие линий намеренно соответствует точной спецификации вида.',30,700,2900,65)
    # Three fixed semantic lanes. Repeat endpoint occurrences instead of crossing cards.
    p=plans['EA-04.6'];p['width']=3000
    for slot,title,x in [('roles','Должности (Business Role)',30),('units','Подразделения (Business Actor)',1000),('context','Функции, сервисы, цели и стейкхолдеры',2000)]:note(p,'lane:'+slot,title,x,145,900,60)
    grouped=defaultdict(list)
    for rid in sorted(er[p['id']]):grouped[rels[rid]['source_id']].append(rels[rid])
    y=280
    for source,items in sorted(grouped.items(),key=lambda x:(not x[0].startswith('OROLE-'),x[0])):
        role=source.startswith('OROLE-');x=40 if role else 1020;h=max(190,len(items)*220-30)
        s=card(p,'source:'+source,source,x,y,650,h)
        for j,r in enumerate(items):
            t=card(p,r['id']+':target',r['target_id'],2040,y+j*220,850,190)
            link(p,r,s,t,[[1850,y+h/2],[1850,y+j*220+95]])
        y+=h+100
    p['footer']=y+40
    p['warning']='Связи с функциями и целями — I, не формальные RACI. Функции TASK-002 переиспользованы; новые функции не создаются.'
    # Hypothesis-only undirected associations: isolated rows, never administrative lines.
    p=plans['EA-04.7'];p['width']=3850;p['footer']=2260
    p['warning']='[H] Все 12 связей — гипотезы координации. Это НЕ официальная иерархия; не доказаны ни подчинение, ни полномочия. Проверка — по оргдокументам.'
    note(p,'hypotheses','[H] НЕ ОФИЦИАЛЬНАЯ ИЕРАРХИЯ. Только проверяемые предположения; все связи Association без стрелок административного подчинения.',30,145,3730,75)
    for j,rid in enumerate(sorted(er[p['id']])):
        r=rels[rid];x=40+(j//6)*1940;y=310+(j%6)*300
        s=card(p,rid+':source',r['source_id'],x,y,620,190)
        t=card(p,rid+':target',r['target_id'],x+1200,y,620,190);link(p,r,s,t)
    for key,p in plans.items():
        if {c['key'] for c in p['cards']}!=ee[key] or {r['id'] for r in p['links']}!=er[key]:raise ValueError('View plan differs from CSV: '+key)
    return list(plans.values())

def main():
    data={p.name:rows(p)[1] for p in MATERIALS.glob('*.csv')}
    if len(data)!=12:raise ValueError('Unexpected CSV set')
    working=ROOT/'models/sbertech.archimate';baseline=ROOT/'models/baseline/source.archimate'
    original=Path(json.loads((ROOT/'reports/baseline.json').read_text(encoding='utf-8'))['source'])
    if digest(original)!=EXPECTED or digest(baseline)!=EXPECTED:raise ValueError('Baseline/source changed')
    shell=shutil.which('pwsh') or shutil.which('powershell')
    gui=subprocess.run([shell,'-NoProfile','-Command',"Get-Process Archi -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -ExpandProperty MainWindowTitle"],capture_output=True,text=True)
    if gui.stdout.strip():raise RuntimeError('Close Archi GUI before writing: '+gui.stdout)
    before=inventory(working);index=catalog_index(before);dependencies=[]
    for d in data['dependencies.csv']:
        o=index.get(d['id'])
        if not o or o['type']!=d['type'] or o['name']!=d['name']:raise ValueError('Unmatched dependency '+d['id'])
        dependencies.append({**d,'xml_id':o['id']})
    sf,old_sources=rows(ROOT/'research/sources.csv');cf,old_claims=rows(ROOT/'research/claims.csv')
    sources,sconf=strict_merge(old_sources,data['sources.csv'],'source_id')
    claims,cconf=strict_merge(old_claims,data['claims.csv'],'claim_id')
    if sconf or cconf:
        write_json(ROOT/'reports/task-005-conflicts.json',{'sources':sconf,'claims':cconf})
        raise ValueError('Evidence registry conflict: stopped before any model mutation')
    sids={r['source_id'] for r in sources};cids={r['claim_id'] for r in claims}
    active={r['id']:r for r in data['elements.csv'] if r['action']=='create_or_reuse'}
    for name,records in data.items():
        for r in records:
            if not set(split(r.get('source_ids','')))<=sids:raise ValueError('Unknown source in '+name)
            refs=split(r.get('claim_ids',''))+split(r.get('claim_id','') if name=='open-questions.csv' else '')+split(r.get('premise_claim_ids',''))
            if not set(refs)<=cids:raise ValueError('Unknown claim in '+name)
    for r in data['relationships.csv']:
        if r['source_id'] not in active and r['source_id'] not in index:raise ValueError('Missing source')
        if r['target_id'] not in active and r['target_id'] not in index:raise ValueError('Missing target')
    plans=view_plans(data)
    checkpoint=ROOT/'models/checkpoints/task-005-before.archimate';checkpoint.parent.mkdir(parents=True,exist_ok=True)
    if not checkpoint.exists():
        task004=json.loads((ROOT/'reports/task-004-result.json').read_text(encoding='utf-8'))
        if digest(working)!=task004['working_sha256']:raise ValueError('Working file differs from accepted TASK-004; audit required')
        with checkpoint.open('xb') as f:f.write(working.read_bytes())
        write_json(ROOT/'reports/task-005-before.json',before)
        write_json(ROOT/'reports/task-005-registry-before.json',{'sources':old_sources,'claims':old_claims})
        write_json(ROOT/'reports/task-005-discovery-before.json',{'products':rows(ROOT/'research/product-discovery.csv')[1],
            'protected_files':{str(p.relative_to(ROOT)):digest(p) for p in [ROOT/'research/cases.csv',ROOT/'research/organization-discovery.csv',*list((ROOT/'research/discovery').rglob('*.csv'))]}})
    checkpoint_sha=digest(checkpoint);previous_sha=digest(working);backup_receipt=backup(working)
    stage=ROOT/'.runtime'/('task005-'+uuid.uuid4().hex);stage.mkdir()
    labels={d['id']:{'name':d['name'],'status':next(p['value'] for p in index[d['id']]['properties'] if p['key']=='Статус')} for d in dependencies}
    labels.update({r['id']:{'name':r['name'],'status':r['status']} for r in active.values()})
    for r in data['leadership.csv']:
        if r['id'] in active:labels[r['id']]['holder']=r['holder']
    cfg={'input':str(working),'output':str(stage/'model.archimate'),'receipt':str(stage/'receipt.json'),
         'export_dir':str(stage),'dependencies':dependencies,'elements':list(active.values()),
         'relationships':data['relationships.csv'],'documentation':documentation(data),'labels':labels,
         'views':plans,'checked_at':'2026-12-09'}
    write_json(ROOT/'.runtime/task005-build.json',cfg)
    subprocess.run([shell,'-NoProfile','-File',str(ROOT/'scripts/archi-cli.ps1'),'--script.runScript',str(ROOT/'scripts/task005_model.ajs'),'--abortOnException'],check=True)
    native=json.loads(Path(cfg['receipt']).read_text(encoding='utf-8'))
    old_objects={e.get('id'):normalized(e) for e in concepts(read_model(checkpoint))}
    new_objects={e.get('id'):normalized(e) for e in concepts(read_model(cfg['output']))}
    if any(new_objects.get(k)!=v for k,v in old_objects.items()):raise ValueError('Previous object/view changed')
    checked=validate(cfg['output'],checkpoint)
    historical={json.dumps(i,sort_keys=True,ensure_ascii=False) for i in validate(checkpoint)['issues']}
    new_issues=[i for i in checked['issues'] if json.dumps(i,sort_keys=True,ensure_ascii=False) not in historical]
    if new_issues:raise ValueError('New validation issues '+str(new_issues))
    after=inventory(cfg['output']);verify_view_composition(after,plans,native,set())
    rejected_ids={r['id'] for r in native['rejected']};after_index=catalog_index(after)
    for r in list(active.values())+data['relationships.csv']:
        if r['id'] in rejected_ids:continue
        o=after_index[r['id']];props={p['key']:p['value'] for p in o['properties']}
        if o['type']!=r['type'] or o['name']!=r['name'] or any(not props.get(k) for k in REQUIRED):raise ValueError('Invalid metadata/type/name '+r['id'])
        if props['Статус']!=r['status'] or props['Источник']!=r['source_ids'] or props['claim_ids']!=r['claim_ids'] or props['Состояние архитектуры']!='AS-IS':raise ValueError('Evidence mismatch '+r['id'])
    pf,products=rows(ROOT/'research/product-discovery.csv');df,delta=rows(MATERIALS/'product-discovery.csv')
    if pf!=df:raise ValueError('Product schema mismatch')
    products,product_mapping=merge_accumulative(products,delta,'candidate_id')
    # Organization catalogs have their own schema; snapshot registries accumulate by stable ID.
    registries={}
    for name in ['organization-units.csv','leadership.csv','tribes.csv','open-questions.csv']:
        fields,incoming=rows(MATERIALS/name);path=ROOT/'research/organization'/name
        if path.exists():old_fields,existing=rows(path)
        else:old_fields,existing=fields,[]
        if fields!=old_fields:raise ValueError('Organization registry schema mismatch')
        merged,conflicts=strict_merge(existing,incoming,'id')
        if conflicts:raise ValueError('Organization registry conflict '+str(conflicts))
        registries[name]=(fields,merged)
    if digest(working)!=previous_sha or digest(checkpoint)!=checkpoint_sha or digest(original)!=EXPECTED or digest(baseline)!=EXPECTED:raise ValueError('Concurrent modification')
    Path(cfg['output']).replace(working)
    save_csv(ROOT/'research/sources.csv',sf,sources);save_csv(ROOT/'research/claims.csv',cf,claims)
    save_csv(ROOT/'research/product-discovery.csv',pf,products)
    save_csv(ROOT/'research/discovery/task-005/product-discovery.csv',df,delta)
    for name,(fields,records) in registries.items():
        save_csv(ROOT/'research/organization'/name,fields,records)
        save_csv(ROOT/'research/discovery/task-005'/name,rows(MATERIALS/name)[0],data[name])
    org=ROOT/'architecture/organization';org.mkdir(parents=True,exist_ok=True)
    (org/'research.md').write_bytes((MATERIALS/'research.md').read_bytes())
    export=ROOT/'exports/task-005';export.mkdir(parents=True,exist_ok=True)
    for path in native['exports']:shutil.copy2(path,export/Path(path).name)
    native['model_sha256']=digest(working)
    write_json(ROOT/'reports/task-005-native.json',native);write_json(ROOT/'reports/task-005-inventory.json',inventory(working));write_json(ROOT/'reports/task-005-validation.json',checked)
    result={'status':'PARTIAL' if native['rejected'] or native['missing'] else 'PASS','working_sha256':digest(working),
        'baseline_sha256':EXPECTED,'checkpoint_sha256':checkpoint_sha,'backup':backup_receipt,'counts':after['counts'],
        'previous_objects_preserved':len(old_objects),'previous_views_preserved':sum(kind(e)=='ArchimateDiagramModel' for e in concepts(read_model(checkpoint))),
        'dependencies':dependencies,'source_conflicts':sconf,'claim_conflicts':cconf,'new_violations':new_issues,
        'overall_validation':checked['validation_status'],'historical_errors':checked['errors'],'historical_warnings':checked['warnings'],
        'registry_counts':{'sources':len(sources),'claims':len(claims)},'accumulative_counts':{'product-discovery.csv':len(products),**{n:len(v[1]) for n,v in registries.items()}},
        'product_mapping':product_mapping,'byte_identical_to_previous_run':previous_sha==digest(working),'view_plans':plans,
        'material_sha256':{p.name:digest(p) for p in MATERIALS.iterdir() if p.is_file()}}
    write_json(ROOT/'reports/task-005-result.json',result)
    print(json.dumps({k:result[k] for k in ['status','counts','registry_counts','accumulative_counts','byte_identical_to_previous_run']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
