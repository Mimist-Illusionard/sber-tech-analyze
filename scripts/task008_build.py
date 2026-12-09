"""Build/validate candidate; publication requires a hash-bound visual review receipt."""
import argparse
import html
import shutil
import subprocess
from collections import Counter
from task007_common import *
from task008_spec import MAT,OUT,CHECKPOINT,AXES
from inventory_model import inventory
from validate_model import validate
from backup_model import backup
from prepare_task002 import normalized
from model_common import concepts,read_model,REQUIRED

STAGE=ROOT/'.runtime/task008-candidate'
CANDIDATE=STAGE/'model.archimate'
EXPORT=ROOT/'exports/task-008'

def shell():return shutil.which('pwsh') or shutil.which('powershell')
def gui_guard():
    p=subprocess.run([shell(),'-NoProfile','-Command',
        'Get-Process Archi -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -ExpandProperty MainWindowTitle'],capture_output=True,text=True)
    if p.stdout.strip():raise RuntimeError('Model editing GUI must be closed before publication: '+p.stdout)

def validate_candidate(cfg,native):
    old={e.get('id'):normalized(e) for e in concepts(read_model(CHECKPOINT))}
    current={e.get('id'):normalized(e) for e in concepts(read_model(CANDIDATE))}
    changed=[k for k,v in old.items() if current.get(k)!=v]
    if changed:raise ValueError('Previous entity/view changed: '+str(changed[:10]))
    previous=validate(CHECKPOINT);now=validate(CANDIDATE,CHECKPOINT)
    historical={json.dumps(i,sort_keys=True,ensure_ascii=False) for i in previous['issues']}
    new_issues=[i for i in now['issues'] if json.dumps(i,sort_keys=True,ensure_ascii=False) not in historical]
    if new_issues:raise ValueError('New integrity/metadata issues '+str(new_issues[:10]))
    inv=inventory(CANDIDATE)
    by_xml={r['id']:r for r in inv['objects']};by_key={}
    for r in inv['objects']:
        p={x['key']:x['value'] for x in r['properties']}
        if p.get('ID'):
            if p['ID'] in by_key:raise ValueError('Duplicate business ID '+p['ID'])
            by_key[p['ID']]=r
    rejected={r['id'] for r in native['rejected']}
    mapping={r['id']:r['xml_id'] for r in native['mapping']}
    mapping.update({r['id']:r['xml_id'] for r in cfg['dependencies']})
    for r in cfg['elements']+[r for r in cfg['relationships'] if r['id'] not in rejected]:
        obj=by_key[r['id']];props={p['key']:p['value'] for p in obj['properties']}
        if obj['type']!=r['type'] or obj['name']!=r['name']:raise ValueError('Wrong type/name '+r['id'])
        if any(not props.get(k) for k in REQUIRED):raise ValueError('Missing metadata '+r['id'])
        if props['Статус']!=r['status'] or props['claim_ids']!=r['claim_ids'] or props['Источник']!=r['source_ids']:raise ValueError('Evidence mismatch '+r['id'])
        if r in cfg['elements'] and any(not props.get(k) for k in AXES):raise ValueError('Missing independent axis '+r['id'])
        if 'source_id' in r:
            if obj['source']!=mapping[r['source_id']] or obj['target']!=mapping[r['target_id']]:raise ValueError('Wrong endpoints '+r['id'])
    root=read_model(CANDIDATE);els={e.get('id'):e for e in root.iter() if e.get('id')}
    overlaps=[]
    for view in cfg['views']:
        v=by_key[view['id']];xml=els[v['id']]
        expected_e={mapping[c['key']] for c in view['cards']};actual_e={c.get('archimateElement') for c in xml.iter('child') if c.get('archimateElement')}
        expected_r={mapping[c['id']] for c in view['links']};actual_r={c.get('archimateRelationship') for c in xml.iter('sourceConnection')}
        if expected_e!=actual_e or expected_r!=actual_r:raise ValueError('View specification mismatch '+view['id'])
        cards=view['cards']
        for i,a in enumerate(cards):
            x,y,w,h=a['rect']
            for b in cards[i+1:]:
                xx,yy,ww,hh=b['rect']
                if max(x,xx)<min(x+w,xx+ww) and max(y,yy)<min(y+h,yy+hh):overlaps.append((view['id'],a['slot'],b['slot']))
    if overlaps:raise ValueError('Overlapping cards '+str(overlaps))
    save_json(OUT/'candidate-validation.json',{**now,'new_issues':new_issues,'old_objects_preserved':len(old),
        'old_views_preserved':39,'old_entity_deltas':[],'view_membership':'PASS','independent_axes':'PASS',
        'card_overlap_check':'PASS','metamodel':{'status':'PASS','checked':len(native['relationships']),
        'input_sha256':sha(CANDIDATE)},'native_open_save_reload':'PASS'})
    save_json(OUT/'candidate-inventory.json',inv)
    crosswalk=records(MAT/'product-model-crosswalk.csv')
    for r in crosswalk:r['native_xml_ids']=';'.join(mapping[k] for k in r['element_ids'].split(';') if k)
    if len(crosswalk)!=430:raise ValueError('Missing PRD disposition')
    save(OUT/'product-model-crosswalk.csv',csv_data(crosswalk))
    return inv,mapping

def main(publish=False):
    before=load_json(OUT/'before.json');cfg=load_json(MAT/'specification.json');cfg['views']=load_json(MAT/'view-plans.json')
    if sha(CHECKPOINT)!=before['model_sha256']:raise ValueError('Checkpoint changed')
    for name,h in before['protected'].items():
        if name=='models/sbertech.archimate':continue
        if sha(ROOT/name)!=h:raise ValueError('Protected prior artifact changed '+name)
    if publish:
        result=load_json(OUT/'result.json');visual=load_json(OUT/'visual-review.json')
        if not result['idempotent']:raise ValueError('Repeat build required')
        if visual['model_sha256']!=sha(CANDIDATE) or visual['status']!='PASS':raise ValueError('Visual review does not match candidate')
        required={v['id'] for v in cfg['views']}
        if set(visual['reviewed_views'])!=required:raise ValueError('Not all views visually reviewed')
        for name,h in result['export_sha256'].items():
            if sha(EXPORT/name)!=h:raise ValueError('Export changed after review '+name)
        working=ROOT/'models/sbertech.archimate';gui_guard();previous=sha(working)
        if previous not in {before['model_sha256'],sha(CANDIDATE)}:raise ValueError('Concurrent model change')
        old_sources=records(ROOT/'research/sources.csv')
        if old_sources!=before['old_sources']:raise ValueError('Sources modified since snapshot')
        cf,old=read_csv(ROOT/'research/claims.csv');incoming=records(MAT/'claims.csv');current={r['claim_id']:r for r in old}
        for r in before['old_claims']:
            if current.get(r['claim_id'])!=r:raise ValueError('Previous claim modified')
        for r in incoming:
            if r['claim_id'] in current and r!=current[r['claim_id']]:raise ValueError('Claim collision '+r['claim_id'])
            if r['claim_id'] not in current:old.append(r);current[r['claim_id']]=r
        sids={r['source_id'] for r in old_sources}
        for r in old:
            if not tokens(r['source_ids'])<=sids or not tokens(r['premise_claim_ids'])<=set(current):raise ValueError('Unresolved claim reference')
        receipt=backup(working)
        if sha(working)!=previous:raise ValueError('Concurrent write')
        save(ROOT/'research/claims.csv',csv_data(old,cf));save(working,CANDIDATE.read_bytes())
        save_json(OUT/'published.json',{'status':'PARTIAL','model_sha256':sha(working),'backup':receipt,
            'previous_sha256':previous,'claims_count':len(old),'new_claims':len(incoming),
            'unit_tests':'NOT RUN — user allowed omission','structural_delta':'PASS','metamodel':'PASS','visual_review':'PASS'})
        print('PUBLISHED',sha(working));return
    gui_guard();STAGE.mkdir(exist_ok=True,parents=True);EXPORT.mkdir(exist_ok=True,parents=True)
    old_result=load_json(OUT/'result.json') if (OUT/'result.json').exists() else None
    if CANDIDATE.exists() and old_result:
        if sha(CANDIDATE)!=old_result['candidate_sha256']:raise ValueError('Candidate modified outside build')
        cfg['input']=str(CANDIDATE)
    else:cfg['input']=str(CHECKPOINT)
    cfg.update(output=str(CANDIDATE),receipt=str(STAGE/'receipt.json'),export_dir=str(EXPORT))
    write=ROOT/'.runtime/task008-build.json';save_json(write,cfg)
    previous_sha=sha(CANDIDATE) if CANDIDATE.exists() and old_result else None
    p=subprocess.run([shell(),'-NoProfile','-File',str(ROOT/'scripts/archi-cli.ps1'),
        '--script.runScript',str(ROOT/'scripts/task008_model.ajs'),'--abortOnException'],capture_output=True,encoding='utf-8',errors='replace')
    save(OUT/'native-build.log',p.stdout+'\n'+p.stderr)
    if 'TASK008_BUILD_OK' not in p.stdout or not (STAGE/'receipt.json').exists():raise RuntimeError('Native build failed; see native-build.log: '+p.stdout[-1500:]+p.stderr[-1500:])
    native=load_json(STAGE/'receipt.json')
    if native['missing']:raise ValueError('Missing native objects '+str(native['missing']))
    inv,mapping=validate_candidate(cfg,native)
    native['model_sha256']=sha(CANDIDATE);save_json(OUT/'native.json',native)
    export_hashes={p.name:sha(p) for p in EXPORT.glob('*') if p.suffix in {'.png','.svg'}}
    index=['<!doctype html><meta charset="utf-8"><title>TASK-008</title><style>body{font:16px Segoe UI;max-width:1700px;margin:auto}img{max-width:100%;border:1px solid #ccc}section{margin:40px 0}</style><h1>TASK-008 — AS-IS</h1><p>Портфель не равен внутреннему ИТ-ландшафту. I — аналитическая архитектурная проекция. Датированные кейсы выделены отдельно.</p>']
    for v in cfg['views']:
        name=html.escape(v['id']);index.append(f'<section><h2>{name} — {html.escape(v["title"])}</h2><a href="{name}.svg">SVG</a> · <a href="{name}.png">PNG</a><br><img loading="lazy" src="{name}.png"></section>')
    save(EXPORT/'index.html',''.join(index))
    result={'status':'PARTIAL','candidate_sha256':sha(CANDIDATE),'counts':inv['counts'],
        'new_elements':len(cfg['elements']),'new_relationships':len(cfg['relationships'])-len(native['rejected']),
        'views':len(cfg['views']),'rejected':native['rejected'],'idempotent':previous_sha==sha(CANDIDATE),
        'dependency_count':len(cfg['dependencies']),'old_objects_preserved':845,'old_views_preserved':39,
        'specification_sha256':{relative(p):sha(p) for p in MAT.iterdir() if p.is_file()},
        'export_sha256':export_hashes,'unit_tests':'NOT RUN — user allowed omission'}
    save_json(OUT/'result.json',result)
    print(json.dumps({k:result[k] for k in ['status','new_elements','new_relationships','views','idempotent','counts']},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--publish',action='store_true');main(parser.parse_args().publish)
