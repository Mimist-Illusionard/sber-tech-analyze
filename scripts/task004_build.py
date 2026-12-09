"""TASK-004 exact CSV build, protected checkpoint, strict registry merge, 12 native views."""
from collections import Counter, defaultdict
import copy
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

MATERIALS=ROOT/'tasks/TASK-004-materials'
TITLES={
 'EA-03':'Миссия и стратегические цели','EA-03.1':'Стейкхолдеры и драйверы',
 'EA-03.2a':'Мотивация: рынок, клиенты и надёжность','EA-03.2b':'Мотивация: безопасность и ИИ',
 'EA-03.2c':'Мотивация: сообщество, партнёрства и компетенции',
 'EA-03.3a':'Стратегия: рынок, клиенты и надёжность','EA-03.3b':'Стратегия: безопасность и ИИ',
 'EA-03.3c':'Стратегия: сообщество, партнёрства и компетенции','EA-03.4':'Принципы и цели',
 'EA-03.5':'Выведенные требования и ограничения','EA-03.6':'Цели и существующие бизнес-функции',
 'EA-03.7':'Публично сообщённые результаты и цели'}

def strict_merge(old,incoming,key):
    result=copy.deepcopy(old);index={r[key]:r for r in result};conflicts=[]
    if len(index)!=len(result):raise ValueError('Duplicate existing registry ID')
    for row in incoming:
        if row[key] in index and row!=index[row[key]]:conflicts.append(row[key]);continue
        if row[key] not in index:result.append(dict(row));index[row[key]]=row
    return result,conflicts

def catalog_index(inv):
    index={}
    for obj in inv['objects']:
        for p in obj['properties']:
            if p['key']=='ID':
                if p['value'] in index:raise ValueError('Duplicate research ID '+p['value'])
                index[p['value']]=obj
    return index

def view_plans(data):
    expected_e=defaultdict(set);expected_r=defaultdict(set)
    for r in data['view-elements.csv']:expected_e[r['view_id']].add(r['element_id'])
    for r in data['view-relationships.csv']:expected_r[r['view_id']].add(r['relationship_id'])
    rels={r['id']:r for r in data['relationships.csv']};themes={r['theme_id']:r for r in data['themes.csv']}
    plans={key:{'id':key,'title':title,'width':2400,'footer':1300,'notes':[],'cards':[],'links':[],
                'warning':'Повторные карточки с одним ID ссылаются на один семантический объект.'} for key,title in TITLES.items()}
    def card(p,slot,key,x,y,w=440,h=170):
        p['cards'].append({'slot':slot,'key':key,'rect':[x,y,w,h]});return slot
    def note(p,slot,text,x,y,w,h=55,size=13):p['notes'].append({'slot':slot,'text':text,'rect':[x,y,w,h],'size':size})
    def link(p,r,source,target,route=None):
        d={'id':r['id'],'source_slot':source,'target_slot':target}
        if route is not None:d['route']=route
        p['links'].append(d)
    def relation(p,source,target):return next(r for r in rels.values() if r['id'] in expected_r[p['id']] and r['source_id']==source and r['target_id']==target)
    # One top-level goal and 3x3 goals; explicit orthogonal paths around upper rows.
    p=plans['EA-03'];p['width']=2920;p['footer']=1820
    card(p,'root','MOT-G-00',1160,300,520,170)
    note(p,'values','Публичные корпоративные установки (F-083, S-002): «Всё для клиента», «Стремление к совершенству», «Взгляд в будущее».\nЭто не новые Value ArchiMate. Девять целей ниже — аналитическое разбиение, не утверждённая корпоративная карта.',30,145,2800,105)
    for i in range(1,10):
        col=(i-1)%3;row=(i-1)//3;x=60+col*1030;y=650+row*350;key=f'MOT-G-{i:02}'
        slot=card(p,'goal:'+key,key,x,y,520,170)
        trunk=x+610+row*35
        link(p,relation(p,key,'MOT-G-00'),slot,'root',[[trunk,y+85],[trunk,520+row*30],[1420,520+row*30]])
    # Nine thematic blocks, preserving all 28 distinct elements in one view.
    p=plans['EA-03.1'];p['width']=3750;p['footer']=2200
    for i in range(1,10):
        t=themes[f'{i:02}'];col=(i-1)%3;row=(i-1)//3;x=40+col*1250;y=160+row*650
        note(p,'theme:'+t['theme_id'],t['theme_id']+'. '+t['name'],x,y,1190,55)
        driver=t['driver_id'];target=card(p,'driver:'+driver,driver,x+720,y+240,440,170)
        links=[r for r in rels.values() if r['id'] in expected_r[p['id']] and r['target_id']==driver]
        for j,r in enumerate(links):
            sy=y+90+j*130;source=card(p,r['id']+':source',r['source_id'],x,sy,380,110)
            trunk=x+500+abs((sy+55)-(y+325))//5
            link(p,r,source,target,[[trunk,sy+55],[trunk,y+325]])
    # Motivation bands. Driver -> Goal bypasses Assessment via a separate upper corridor.
    for code,ids in [('EA-03.2a',range(1,5)),('EA-03.2b',range(5,7)),('EA-03.2c',range(7,10))]:
        p=plans[code];p['width']=2470;p['footer']=220+len(ids)*660
        for row,i in enumerate(ids):
            t=themes[f'{i:02}'];y=160+row*660
            note(p,'theme:'+t['theme_id'],t['theme_id']+'. '+t['name'],30,y,2380,55)
            d=card(p,'driver:'+t['theme_id'],t['driver_id'],650,y+230,440,180)
            a=card(p,'assessment:'+t['theme_id'],t['assessment_id'],1320,y+230,440,180)
            g=card(p,'goal:'+t['theme_id'],t['goal_id'],2000,y+230,440,180)
            stlinks=[r for r in rels.values() if r['id'] in expected_r[code] and r['target_id']==t['driver_id']]
            for j,r in enumerate(stlinks):
                sy=y+100+j*130;s=card(p,r['id']+':st',r['source_id'],30,sy,370,110)
                trunk=470+abs((sy+55)-(y+320))//8
                link(p,r,s,d,[[trunk,sy+55],[trunk,y+320]])
            link(p,relation(p,t['driver_id'],t['assessment_id']),d,a)
            link(p,relation(p,t['assessment_id'],t['goal_id']),a,g)
            link(p,relation(p,t['driver_id'],t['goal_id']),d,g,[[870,y+100],[2220,y+100]])
    # Strategy: actual arrows from Course of Action and expected Outcome to Goal.
    for code,ids in [('EA-03.3a',range(1,5)),('EA-03.3b',range(5,7)),('EA-03.3c',range(7,10))]:
        p=plans[code];p['width']=2390;p['footer']=300+len(ids)*280
        for slot,title,x in [('course','Course of Action [I]',30),('goal','Goal [I]',900),('outcome','Outcome [I] — ОЖИДАЕМЫЙ',1770)]:
            note(p,'column:'+slot,title,x,145,550,55)
        for row,i in enumerate(ids):
            t=themes[f'{i:02}'];y=255+row*280
            c=card(p,'course:'+t['theme_id'],t['course_id'],30,y,550,180)
            g=card(p,'goal:'+t['theme_id'],t['goal_id'],900,y,550,180)
            o=card(p,'outcome:'+t['theme_id'],t['outcome_id'],1770,y,550,180)
            link(p,relation(p,t['course_id'],t['goal_id']),c,g)
            link(p,relation(p,t['outcome_id'],t['goal_id']),o,g)
    # Principles, derived requirements and public observations: isolated relation rows.
    for code,columns in [('EA-03.4',1),('EA-03.5',2),('EA-03.7',1)]:
        p=plans[code];items=[rels[rid] for rid in sorted(expected_r[code])];per_col=(len(items)+columns-1)//columns
        p['width']=columns*1530-25;p['footer']=250+per_col*260
        subtitles={'EA-03.4':'Аналитически нормализованные принципы — не утверждённый внутренний регламент',
                   'EA-03.5':'Выведенные ожидания и применимые ограничения — не единые обязательные SLA',
                   'EA-03.7':'F фиксирует публичное сообщение; Influence [I] не означает полного достижения цели'}
        note(p,'explanation',subtitles[code],30,145,p['width']-35,65)
        for k,r in enumerate(items):
            col=k//per_col;row=k%per_col;x=40+col*1530;y=250+row*260
            s=card(p,r['id']+':source',r['source_id'],x,y,550,180)
            t=card(p,r['id']+':target',r['target_id'],x+900,y,550,180);link(p,r,s,t)
    # Function contribution grouped by goal; function occurrences reference TASK-002 objects.
    p=plans['EA-03.6'];p['width']=3750;p['footer']=2120
    for i in range(1,9):
        col=(i-1)%3;row=(i-1)//3;x=40+col*1250;y=160+row*620;goal=f'MOT-G-{i:02}'
        note(p,'theme:'+str(i),f'{i:02}. '+themes[f'{i:02}']['name']+' · предполагаемый вклад, не RACI',x,y,1190,60)
        target=card(p,'goal:'+goal,goal,x+720,y+240,440,170)
        for j,r in enumerate(r for r in rels.values() if r['id'] in expected_r[p['id']] and r['target_id']==goal):
            sy=y+100+j*145;s=card(p,r['id']+':fn',r['source_id'],x,sy,380,120)
            trunk=x+500+abs((sy+60)-(y+325))//5
            link(p,r,s,target,[[trunk,sy+60],[trunk,y+325]])
    for code,p in plans.items():
        if {c['key'] for c in p['cards']}!=expected_e[code] or {c['id'] for c in p['links']}!=expected_r[code]:raise ValueError('Plan violates exact composition '+code)
    if len(plans)!=12:raise ValueError('TASK-004 requires exactly twelve views')
    return list(plans.values())

def verify_view_composition(inv,plans,native,blocked):
    index=catalog_index(inv);by_id={o['id']:o for o in inv['objects']}
    skipped={r['id'] for r in native['rejected']}|set(blocked)
    for p in plans:
        v=index[p['id']]
        expected_e={index[c['key']]['id'] for c in p['cards'] if c['key'] not in skipped and c['key'] in index}
        expected_r={index[c['id']]['id'] for c in p['links'] if c['id'] not in skipped and c['id'] in index}
        actual_e={c['element'] for c in v['occurrences'] if c['element']}
        actual_r={c.get('archimateRelationship') for c in v['connections']}
        if actual_e!=expected_e or actual_r!=expected_r:raise ValueError('Actual view coverage differs '+p['id'])

def main():
    data={p.name:rows(p)[1] for p in MATERIALS.glob('*.csv')}
    if len(data)!=11:raise ValueError('Unexpected material set')
    working=ROOT/'models/sbertech.archimate';baseline=ROOT/'models/baseline/source.archimate'
    original=Path(json.loads((ROOT/'reports/baseline.json').read_text(encoding='utf-8'))['source'])
    if digest(original)!=EXPECTED or digest(baseline)!=EXPECTED:raise ValueError('Baseline/source changed')
    shell=shutil.which('pwsh') or shutil.which('powershell')
    gui=subprocess.run([shell,'-NoProfile','-Command',"Get-Process Archi -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -ExpandProperty MainWindowTitle"],capture_output=True,text=True)
    if gui.stdout.strip():raise RuntimeError('Close Archi GUI before writing: '+gui.stdout)
    before=inventory(working);index=catalog_index(before);dependencies=[];blocked=[]
    for d in data['dependencies.csv']:
        o=index.get(d['id'])
        if o and o['type']==d['type'] and o['name']==d['name']:dependencies.append({**d,'xml_id':o['id']})
        else:blocked.append({'id':d['id'],'reason':'Dependency not matched by stable ID, type and meaning'})
    sf,old_sources=rows(ROOT/'research/sources.csv');cf,old_claims=rows(ROOT/'research/claims.csv')
    new_sources,source_conflicts=strict_merge(old_sources,data['sources.csv'],'source_id')
    blocked_claims=set()
    old_claim_index={r['claim_id']:r for r in old_claims}
    for r in data['claims.csv']:
        if set(split(r['source_ids']))&set(source_conflicts) or (r['claim_id'] in old_claim_index and old_claim_index[r['claim_id']]!=r):blocked_claims.add(r['claim_id'])
    while True:
        previous=set(blocked_claims)
        for r in data['claims.csv']:
            if set(split(r['premise_claim_ids']))&blocked_claims:blocked_claims.add(r['claim_id'])
        if previous==blocked_claims:break
    new_claims,claim_conflicts=strict_merge(old_claims,[r for r in data['claims.csv'] if r['claim_id'] not in blocked_claims],'claim_id')
    source_ids={r['source_id'] for r in new_sources};claim_ids={r['claim_id'] for r in new_claims}
    blocked_ids={r['id'] for r in blocked}
    for r in data['elements.csv']:
        if set(split(r['source_ids']))&set(source_conflicts) or set(split(r['claim_ids']))&blocked_claims:
            blocked.append({'id':r['id'],'reason':'Conflicting evidence registry entry'});blocked_ids.add(r['id'])
    for r in data['relationships.csv']:
        if r['source_id'] in blocked_ids or r['target_id'] in blocked_ids or set(split(r['source_ids']))&set(source_conflicts) or set(split(r['claim_ids']))&blocked_claims:
            blocked.append({'id':r['id'],'reason':'Blocked endpoint or evidence'});blocked_ids.add(r['id'])
    for records in [new_claims,data['elements.csv'],data['relationships.csv'],data['themes.csv'],data['product-discovery.csv'],data['organization-discovery.csv']]:
        for r in records:
            if r.get('id') in blocked_ids or r.get('claim_id') in blocked_claims:continue
            if not set(split(r.get('source_ids','')))<=source_ids:raise ValueError('Unknown source reference')
            refs=split(r.get('claim_ids',''))+split(r.get('premise_claim_ids',''))
            if not set(refs)<=claim_ids and not set(refs)&blocked_claims:raise ValueError('Unknown claim reference')
    checkpoint=ROOT/'models/checkpoints/task-004-before.archimate';checkpoint.parent.mkdir(parents=True,exist_ok=True)
    if not checkpoint.exists():
        with checkpoint.open('xb') as f:f.write(working.read_bytes())
        write_json(ROOT/'reports/task-004-before.json',before)
        write_json(ROOT/'reports/task-004-registry-before.json',{'sources':old_sources,'claims':old_claims})
        write_json(ROOT/'reports/task-004-discovery-before.json',{'product-discovery.csv':rows(ROOT/'research/product-discovery.csv')[1],
            'organization-discovery.csv':rows(ROOT/'research/organization-discovery.csv')[1] if (ROOT/'research/organization-discovery.csv').exists() else []})
    checkpoint_sha=digest(checkpoint);previous_sha=digest(working);backup_receipt=backup(working)
    stage_dir=ROOT/'.runtime'/('task004-'+uuid.uuid4().hex);stage_dir.mkdir()
    labels={d['id']:{'name':d['name'],'status':next(p['value'] for p in index[d['id']]['properties'] if p['key']=='Статус')} for d in dependencies}
    labels.update({r['id']:{'name':r['name'],'status':r['status'],'sources':r['source_ids'],'claims':r['claim_ids']} for r in data['elements.csv']})
    plans=view_plans(data)
    cfg={'input':str(working),'output':str(stage_dir/'model.archimate'),'receipt':str(stage_dir/'receipt.json'),'export_dir':str(stage_dir),
         'dependencies':dependencies,'elements':[r for r in data['elements.csv'] if r['id'] not in blocked_ids],
         'relationships':[r for r in data['relationships.csv'] if r['id'] not in blocked_ids],
         'labels':labels,'views':plans,'checked_at':'2026-12-09'}
    write_json(ROOT/'.runtime/task004-build.json',cfg)
    subprocess.run([shell,'-NoProfile','-File',str(ROOT/'scripts/archi-cli.ps1'),'--script.runScript',str(ROOT/'scripts/task004_model.ajs'),'--abortOnException'],check=True)
    native=json.loads(Path(cfg['receipt']).read_text(encoding='utf-8'))
    old_objects={e.get('id'):normalized(e) for e in concepts(read_model(checkpoint))}
    after=inventory(cfg['output']);new_objects={e.get('id'):normalized(e) for e in concepts(read_model(cfg['output']))}
    if any(new_objects.get(k)!=v for k,v in old_objects.items()):raise ValueError('Previous semantic content/view changed')
    checked=validate(cfg['output'],checkpoint)
    historical={json.dumps(i,sort_keys=True,ensure_ascii=False) for i in validate(checkpoint)['issues']}
    new_issues=[i for i in checked['issues'] if json.dumps(i,sort_keys=True,ensure_ascii=False) not in historical]
    if new_issues:raise ValueError('New validation issues '+str(new_issues))
    verify_view_composition(after,plans,native,blocked_ids)
    after_index=catalog_index(after);rejected_ids={r['id'] for r in native['rejected']}
    for r in data['elements.csv']+data['relationships.csv']:
        if r['action']!='create_or_reuse' or r['id'] in blocked_ids|rejected_ids:continue
        obj=after_index[r['id']];props={p['key']:p['value'] for p in obj['properties']}
        if obj['type']!=r['type'] or obj['name']!=r['name'] or any(not props.get(k) for k in REQUIRED):raise ValueError('Object metadata/type/name mismatch')
        if props['Статус']!=r['status'] or props['claim_ids']!=r['claim_ids'] or props['Состояние архитектуры']!='AS-IS':raise ValueError('Evidence/state mismatch')
    deltas={};accumulated={};accum_maps={}
    for name in ['product-discovery.csv','organization-discovery.csv']:
        fields,delta=rows(MATERIALS/name);path=ROOT/'research'/name
        if path.exists():old_fields,existing=rows(path)
        else:old_fields,existing=fields,[]
        if fields!=old_fields:raise ValueError('Discovery schema mismatch')
        merged,mapping=merge_accumulative(existing,delta,'candidate_id')
        deltas[name]=(fields,delta);accumulated[name]=(fields,merged);accum_maps[name]=mapping
    if digest(working)!=previous_sha or digest(checkpoint)!=checkpoint_sha or digest(original)!=EXPECTED or digest(baseline)!=EXPECTED:raise ValueError('Concurrent modification')
    Path(cfg['output']).replace(working)
    save_csv(ROOT/'research/sources.csv',sf,new_sources);save_csv(ROOT/'research/claims.csv',cf,new_claims)
    for name,(fields,records) in accumulated.items():save_csv(ROOT/'research'/name,fields,records)
    for name,(fields,records) in deltas.items():save_csv(ROOT/'research/discovery/task-004'/name,fields,records)
    motivation=ROOT/'architecture/motivation';motivation.mkdir(parents=True,exist_ok=True)
    (motivation/'research.md').write_bytes((MATERIALS/'research.md').read_bytes())
    for name in ['themes.csv','proposed-metrics.csv']:save_csv(motivation/name,rows(MATERIALS/name)[0],data[name])
    export=ROOT/'exports/task-004';export.mkdir(parents=True,exist_ok=True)
    for p in native['exports']:shutil.copy2(p,export/Path(p).name)
    native['model_sha256']=digest(working)
    write_json(ROOT/'reports/task-004-native.json',native);write_json(ROOT/'reports/task-004-inventory.json',inventory(working));write_json(ROOT/'reports/task-004-validation.json',checked)
    result={'status':'PARTIAL' if blocked or native['rejected'] or native['missing'] else 'PASS','working_sha256':digest(working),
        'baseline_sha256':EXPECTED,'checkpoint_sha256':checkpoint_sha,'backup':backup_receipt,'counts':after['counts'],
        'previous_objects_preserved':len(old_objects),'previous_views_preserved':sum(o['category']=='views' for o in json.loads((ROOT/'reports/task-004-before.json').read_text(encoding='utf-8'))['objects']),
        'dependencies':dependencies,'blocked':blocked,'source_conflicts':source_conflicts,'claim_conflicts':sorted(blocked_claims|set(claim_conflicts)),
        'new_violations':new_issues,'overall_validation':checked['validation_status'],'historical_errors':checked['errors'],'historical_warnings':checked['warnings'],
        'registry_counts':{'sources':len(new_sources),'claims':len(new_claims)},'accumulative_counts':{k:len(v[1]) for k,v in accumulated.items()},
        'accumulative_mapping':accum_maps,'byte_identical_to_previous_run':previous_sha==digest(working),'view_plans':plans,
        'material_sha256':{p.name:digest(p) for p in MATERIALS.iterdir() if p.is_file()}}
    write_json(ROOT/'reports/task-004-result.json',result)
    print(json.dumps({k:result[k] for k in ['status','counts','registry_counts','accumulative_counts','byte_identical_to_previous_run','new_violations']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
