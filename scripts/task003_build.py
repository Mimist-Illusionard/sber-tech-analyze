"""TASK-003: catalog-driven jArchi build with additive registries and exact view coverage."""
from collections import Counter, defaultdict
import copy
import csv
import html
import json
from pathlib import Path
import shutil
import subprocess
import uuid
from model_common import ROOT, REQUIRED, concepts, digest, properties, read_model, write_json
from backup_model import backup
from inventory_model import inventory
from validate_model import validate
from prepare_task002 import EXPECTED, normalized
from task002_build import rows, save_csv, table

MATERIALS=ROOT/'tasks/TASK-003-materials'
LEGACY_REUSE={'ST-035':'id-9bbbb3f45e2a58009236d0394c595cca'}
TITLES={'EA-02':'Общая карта заинтересованных сторон','EA-02.1':'Внутренние заинтересованные стороны',
 'EA-02.2':'Внешние заинтересованные стороны — категории','EA-02.2a':'Конкретные организации и сообщества',
 'EA-02.2b':'ЦИПР-2026 — объявленные сотрудничества и комплекс ENTERPRISE',
 'EA-02.3a':'Предоставляемые ценности','EA-02.3b':'Потенциальные встречные ценности'}

def split(value):return [s.strip() for s in value.split(';') if s.strip()]

def merge_registry(existing,incoming,key):
    """Never replace an old row. Allocate a deterministic local ID on content collision."""
    result=copy.deepcopy(existing);index={r[key]:r for r in result};mapping={}
    if len(index)!=len(result):raise ValueError('Duplicate existing '+key)
    for source in incoming:
        row=dict(source);ident=row[key];candidate=ident;suffix=1
        while candidate in index and index[candidate]!={**row,key:candidate}:
            candidate=ident+'-T003'+('' if suffix==1 else '-'+str(suffix));suffix+=1
        mapping[ident]=candidate;row[key]=candidate
        if candidate not in index:result.append(row);index[candidate]=row
    return result,mapping

def rewrite(data,sources,claims):
    for r in data:
        for field,mapping in [('source_ids',sources),('claim_ids',claims),('premise_claim_ids',claims)]:
            if field in r:r[field]=';'.join(mapping.get(x,x) for x in split(r[field]))
        if 'claim_id' in r:r['claim_id']=claims.get(r['claim_id'],r['claim_id'])

def merge_claim_registry(existing,incoming):
    """Allocate claim IDs together with rewritten premise links until mapping stabilizes."""
    mapping={r['claim_id']:r['claim_id'] for r in incoming}
    for _ in range(len(incoming)+2):
        prepared=copy.deepcopy(incoming)
        for r in prepared:r['premise_claim_ids']=';'.join(mapping.get(x,x) for x in split(r.get('premise_claim_ids','')))
        merged,new_mapping=merge_registry(existing,prepared,'claim_id')
        if mapping==new_mapping:return merged,new_mapping
        mapping=new_mapping
    raise ValueError('Cyclic/unstable claim collision mapping')

def merge_accumulative(existing,incoming,key):
    # Exact content equivalence is safe; name/kind alone cannot prove version/ownership identity.
    result=copy.deepcopy(existing);mapping={}
    for row in incoming:
        match=next((r for r in result if {k:v for k,v in r.items() if k!=key}=={k:v for k,v in row.items() if k!=key}),None)
        if match:mapping[row[key]]=match[key];continue
        merged,remap=merge_registry(result,[row],key);result=merged;mapping.update(remap)
    return result,mapping

def plans(data):
    relations={r['id']:r for r in data['relationships.csv']}
    expected_e=defaultdict(set);expected_r=defaultdict(set)
    for r in data['view-elements.csv']:expected_e[r['view_id']].add(r['element_id'])
    for r in data['view-relationships.csv']:expected_r[r['view_id']].add(r['relationship_id'])
    result=[]
    panels={
      'EA-02':[['ST-002','ST-003'],['ST-001','ST-004','ST-005','ST-006'],['ST-007','ST-008','ST-009','ST-010','ST-011','ST-012']],
      'EA-02.1':[['ST-002','ST-013','ST-014','ST-015','ST-016','ST-019','ST-023'],['ST-017','ST-018','ST-020'],['ST-003','ST-021','ST-022','ST-024']],
      'EA-02.2':[['ST-001','ST-004','ST-005','ST-006'],['ST-007','ST-008','ST-009'],['ST-010','ST-011','ST-012']],
      'EA-02.2a':[['ST-025','ST-026','ST-027','ST-028'],['ST-029','ST-030','ST-037','ST-038','ST-039'],['ST-031','ST-032','ST-033','ST-034','ST-035','ST-036']],
      'EA-02.2b':[['ST-040','ST-041','ST-042','ST-043','ST-048','ST-049'],['ST-044','ST-045','ST-046','ST-047','ST-051'],['ST-050','ST-052']]}
    headings={
      'EA-02':['Внутренние участники','Собственник, заказчики, пользователи','Партнёры, государство, образование, сообщество'],
      'EA-02.1':['Руководство и производство','Архитектура и безопасность','Операционное управление и команды'],
      'EA-02.2':['Собственник, клиенты и пользователи','Партнёры','Регуляторы, образование и сообщество'],
      'EA-02.2a':['Внедрения и исполнители','Дистрибуция, использование и испытания','Обучение, гранты и регуляторные роли'],
      'EA-02.2b':['Меморандум и планы сотрудничества','Объявленное сотрудничество','Технологическое партнёрство и представленный ПАК']}
    for code,columns in panels.items():
        p={'id':code,'origin':code,'title':code+'. '+TITLES[code],'subtitle':'Stakeholder и Actor/Role — разные аспекты; контекстные карточки переиспользуются',
           'width':2920,'footer':240+max(map(len,columns))*190,'notes':[],'cards':[],'links':[],
           'warning':'Историческое сообщение не гарантирует активности на дату среза. Меморандум не означает внедрение.'}
        for col,group in enumerate(columns):
            x=40+col*980
            p['notes'].append({'slot':'heading:'+str(col),'rect':[x,140,930,70],'text':headings[code][col]})
            for j,st in enumerate(group):
                r=next(r for r in relations.values() if r['id'] in expected_r[code] and r['source_id']==st)
                y=235+j*190
                p['cards'] += [{'slot':'st:'+st,'key':st,'rect':[x,y,350,140]},
                               {'slot':'context:'+st,'key':r['target_id'],'rect':[x+600,y,310,140]}]
                p['links'].append({'id':r['id'],'source_slot':'st:'+st,'target_slot':'context:'+st})
        result.append(p)
    # Overall map keeps one central enterprise occurrence; detail sheets use repeated context cards.
    overall=result[0];overall['cards']=[];overall['links']=[];overall['notes']=[]
    overall['width']=2620;overall['footer']=1710
    overall['subtitle']='Единый объект предприятия в центре · роли и организации рядом со Stakeholder'
    overall['cards'].append({'slot':'center','key':'ENT-001','rect':[960,760,330,150]})
    overall['notes']=[{'slot':'heading:left','rect':[40,140,820,70],'text':'Внутренние стороны; регулирование, образование и сообщество'},
                      {'slot':'heading:right','rect':[1470,140,1130,70],'text':'Собственник, заказчики и партнёры — Stakeholder ↔ существующий контекст'}]
    for j,st in enumerate(['ST-002','ST-003','ST-010','ST-011','ST-012']):
        rid=next(r['id'] for r in relations.values() if r['source_id']==st and r['id'] in expected_r['EA-02'])
        overall['cards'].append({'slot':'st:'+st,'key':st,'rect':[120,260+j*270,360,140]})
        route_x=[850,780,710,780,850][j]
        overall['links'].append({'id':rid,'source_slot':'st:'+st,'target_slot':'center','route':[[route_x,330+j*270],[route_x,835]]})
    for j,st in enumerate(['ST-001','ST-004','ST-005','ST-006','ST-007','ST-008','ST-009']):
        rel=next(r for r in relations.values() if r['source_id']==st and r['id'] in expected_r['EA-02'])
        y=245+j*195
        overall['cards'] += [{'slot':'st:'+st,'key':st,'rect':[1470,y,360,140]},
                            {'slot':'context:'+st,'key':rel['target_id'],'rect':[2250,y,330,140]}]
        overall['links'].append({'id':rel['id'],'source_slot':'st:'+st,'target_slot':'context:'+st})
    for code,values,caption in [('EA-02.3a',[f'VAL-ST-{i:03}' for i in range(1,10)],'Предоставляемая ценность — аналитическая интерпретация предложения'),
                                ('EA-02.3b',[f'VAL-ST-{i:03}' for i in (10,11,12,14,15)],'Потенциальная встречная ценность, а не подтверждённые транзакции')]:
        columns=[values[:5],values[5:]] if len(values)>5 else [values]
        p={'id':code,'origin':'EA-02.3','title':code+'. '+TITLES[code],'subtitle':caption,'width':len(columns)*1400-20,
           'footer':250+max(map(len,columns))*190,'notes':[],'cards':[],'links':[],
           'warning':'Association ненаправленные. H-002 / VAL-ST-013 отложены; денежные и информационные потоки не утверждаются.'}
        for col,group in enumerate(columns):
            x=40+col*1400
            p['notes'].append({'slot':'heading:'+str(col),'rect':[x,140,1320,60],
                             'text':'Сервис / контекст'+' '*8+'Value [I]'+' '*8+'Заинтересованная сторона' if code.endswith('a') else 'Потенциальный источник'+' '*8+'Value [I]'+' '*8+'Предприятие'})
            for j,value in enumerate(group):
                pair=[r for r in relations.values() if r['id'] in expected_r['EA-02.3'] and r['source_id']==value]
                if len(pair)!=2:raise ValueError('Expected two value associations')
                pair.sort(key=lambda r: not (r['target_id'].startswith('BS-') or (code.endswith('a') and r['target_id']=='ENT-001')))
                if code.endswith('b'):pair.sort(key=lambda r:r['target_id']=='ENT-001')
                y=235+j*190
                p['cards'] += [{'slot':'value:'+value,'key':value,'rect':[x+485,y,340,140]},
                               {'slot':'left:'+value,'key':pair[0]['target_id'],'rect':[x,y,310,140]},
                               {'slot':'right:'+value,'key':pair[1]['target_id'],'rect':[x+1000,y,310,140]}]
                for side,r in zip(['left','right'],pair):p['links'].append({'id':r['id'],'source_slot':'value:'+value,'target_slot':side+':'+value})
        result.append(p)
    for origin in expected_e:
        actual_e={c['key'] for p in result if p['origin']==origin for c in p['cards']}
        actual_r={c['id'] for p in result if p['origin']==origin for c in p['links']}
        if actual_e!=expected_e[origin] or actual_r!=expected_r[origin]:raise ValueError('Plan differs from exact view composition '+origin)
    return result

def matrix_artifacts(data):
    names={r['id']:r['name'] for r in data['stakeholders.csv']};matrix=data['stakeholder-matrix.csv']
    folder=ROOT/'architecture/stakeholders';folder.mkdir(parents=True,exist_ok=True)
    body='# EA-02.4. Матрица влияния и заинтересованности\n\nВспомогательная таблица, не метамодель ArchiMate. Все оценки — I, качественная аналитика, не измерение или опрос. Низкие категории сохраняются даже при отсутствии участников.\n\n'
    body+=table(['ID','Заинтересованная сторона','Влияние','Заинтересованность','Статус','Утверждение','Основание','Измерение'],
                [[r['stakeholder_id'],names[r['stakeholder_id']],r['influence'],r['interest'],r['status'],r['claim_id'],r['rationale'],r['measurement']] for r in matrix])+'\n'
    (folder/'EA-02.4.md').write_text(body,encoding='utf-8')
    export=ROOT/'exports/task-003';export.mkdir(parents=True,exist_ok=True)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="1010" viewBox="0 0 1560 1010">',
         '<rect width="1560" height="1010" fill="white"/>',
         '<g font-family="Segoe UI, sans-serif" fill="#18253b">',
         '<text x="30" y="40" font-size="26">EA-02.4. Влияние и заинтересованность</text>',
         '<text x="30" y="75" font-size="17">Все оценки I · не измерялось · ID раскрыты в сопроводительной таблице из 52 строк</text>']
    for y,influence in enumerate(['Высокое','Среднее','Низкое']):
        for x,interest in enumerate(['Низкая','Средняя','Высокая']):
            a=30+x*510;b=115+y*270;ids=[r['stakeholder_id'] for r in matrix if r['influence']==influence and r['interest']==interest]
            svg.append(f'<rect x="{a}" y="{b}" width="495" height="255" rx="8" fill="#eef2fa" stroke="#8b9cb6"/>')
            lines=[f'Влияние: {influence} · интерес: {interest}',f'{len(ids)} сторон']+[' · '.join(ids[i:i+5]) for i in range(0,len(ids),5)]
            for j,line in enumerate(lines):svg.append(f'<text x="{a+15}" y="{b+30+j*26}" font-size="16">{html.escape(line)}</text>')
    svg+=['<text x="30" y="965" font-size="16">Основание I-005 и stakeholder-matrix.csv; матрица не доказывает полномочия и административное подчинение.</text>','</g></svg>']
    (export/'EA-02.4.svg').write_text('\n'.join(svg),encoding='utf-8')

def check_preserved(before,after):
    old={e.get('id'):e for e in concepts(before)};new={e.get('id'):e for e in concepts(after)}
    for ident,node in old.items():
        if ident not in new:raise ValueError('Previous object removed '+ident)
        if ident in LEGACY_REUSE.values():
            n=copy.deepcopy(new[ident]);old_props=[(p.get('key'),p.get('value')) for p in node.findall('property')]
            now_props=[(p.get('key'),p.get('value')) for p in n.findall('property')]
            if any(x not in now_props for x in old_props):raise ValueError('Legacy metadata replaced')
            for p in list(n.findall('property')):
                if (p.get('key'),p.get('value')) not in old_props:n.remove(p)
            if normalized(node)!=normalized(n):raise ValueError('Reused legacy content changed')
        elif normalized(node)!=normalized(new[ident]):raise ValueError('Previous object/view changed '+ident)

def validate_exact_views(inv,viewplans,native,requested_e,requested_r):
    by_id={o['id']:o for o in inv['objects']};codes={p['value']:o['id'] for o in inv['objects'] for p in o['properties'] if p['key']=='ID'}
    mapped={r['id']:r['xml_id'] for r in native['mapping']};mapped.update(codes)
    covered_e=defaultdict(set);covered_r=defaultdict(set)
    for p in viewplans:
        view=by_id[codes[p['id']]]
        covered_e[p['origin']].update(o['element'] for o in view['occurrences'] if o['element'])
        covered_r[p['origin']].update(c.get('archimateRelationship') for c in view['connections'])
    for origin in {r['view_id'] for r in requested_e}:
        expect_e={mapped[r['element_id']] for r in requested_e if r['view_id']==origin and r['element_id'] in mapped}
        expect_r={mapped[r['relationship_id']] for r in requested_r if r['view_id']==origin and r['relationship_id'] in mapped}
        if covered_e[origin]!=expect_e or covered_r[origin]!=expect_r:raise ValueError('Actual view composition differs '+origin)

def main():
    data={p.name:rows(p)[1] for p in MATERIALS.glob('*.csv')}
    if len(data)!=12:raise ValueError('Unexpected CSV package')
    working=ROOT/'models/sbertech.archimate';baseline=ROOT/'models/baseline/source.archimate'
    original=Path(json.loads((ROOT/'reports/baseline.json').read_text(encoding='utf-8'))['source'])
    if digest(baseline)!=EXPECTED or digest(original)!=EXPECTED:raise ValueError('Protected source mismatch')
    shell=shutil.which('pwsh') or shutil.which('powershell')
    gui=subprocess.run([shell,'-NoProfile','-Command',"Get-Process Archi -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -ExpandProperty MainWindowTitle"],capture_output=True,text=True)
    if gui.stdout.strip():raise RuntimeError('Close Archi GUI before writing: '+gui.stdout)
    inv=inventory(working);code_index=defaultdict(list)
    for o in inv['objects']:
        for prop in o['properties']:
            if prop['key']=='ID':code_index[prop['value']].append(o)
    dependencies=[];blocked=[]
    for d in data['dependencies.csv']:
        matches=code_index[d['id']]
        if len(matches)==1 and matches[0]['type']==d['type'] and matches[0]['name']==d['name']:
            dependencies.append({**d,'xml_id':matches[0]['id']})
        else:blocked.append({'id':d['id'],'reason':'Dependency not uniquely matched by ID/type/meaning'})
    for r in data['elements.csv']:
        if r['id'] in LEGACY_REUSE:r['reuse_xml']=LEGACY_REUSE[r['id']]
    sf,sold=rows(ROOT/'research/sources.csv');cf,cold=rows(ROOT/'research/claims.csv')
    new_sources,source_map=merge_registry(sold,data['sources.csv'],'source_id')
    incoming_claims=copy.deepcopy(data['claims.csv']);rewrite(incoming_claims,source_map,{})
    new_claims,claim_map=merge_claim_registry(cold,incoming_claims)
    for name,records in data.items():
        if name not in ('sources.csv','claims.csv'):rewrite(records,source_map,claim_map)
    source_ids={r['source_id'] for r in new_sources};claim_ids={r['claim_id'] for r in new_claims}
    for records in [new_claims]+[v for k,v in data.items() if k not in ('claims.csv','sources.csv')]:
        for r in records:
            if not set(split(r.get('source_ids','')))<=source_ids:raise ValueError('Unknown source reference')
            if not set(split(r.get('claim_ids',''))+split(r.get('premise_claim_ids','')))<=claim_ids:raise ValueError('Unknown claim reference')
    checkpoint=ROOT/'models/checkpoints/task-003-before.archimate';checkpoint.parent.mkdir(parents=True,exist_ok=True)
    if not checkpoint.exists():
        with checkpoint.open('xb') as f:f.write(working.read_bytes())
        write_json(ROOT/'reports/task-003-before.json',inv)
        write_json(ROOT/'reports/task-003-registry-before.json',{'sources':sold,'claims':cold})
    checkpoint_hash=digest(checkpoint);backup_receipt=backup(working);before_hash=digest(working)
    stage_dir=ROOT/'.runtime'/('task003-'+uuid.uuid4().hex);stage_dir.mkdir()
    labels={d['id']:{'name':d['name'],'status':next((p['value'] for p in code_index[d['id']][0]['properties'] if p['key']=='Статус'),'U')} for d in dependencies}
    labels.update({r['id']:{'name':r['name'],'status':r['status']} for r in data['elements.csv']})
    for r in data['stakeholders.csv']:labels[r['id']]['kind']=r['kind']
    viewplans=plans(data)
    cfg={'input':str(working),'output':str(stage_dir/'model.archimate'),'receipt':str(stage_dir/'receipt.json'),'export_dir':str(stage_dir),
         'elements':data['elements.csv'],'relationships':data['relationships.csv'],'dependencies':dependencies,'labels':labels,'views':viewplans,'method_claim':claim_map.get('P-003','P-003')}
    write_json(ROOT/'.runtime/task003-build.json',cfg)
    subprocess.run([shell,'-NoProfile','-File',str(ROOT/'scripts/archi-cli.ps1'),'--script.runScript',str(ROOT/'scripts/task003_model.ajs'),'--abortOnException'],check=True)
    native=json.loads(Path(cfg['receipt']).read_text(encoding='utf-8'))
    check_preserved(read_model(checkpoint),read_model(cfg['output']))
    after=inventory(cfg['output']);checked=validate(cfg['output'],checkpoint)
    old_issues={json.dumps(i,sort_keys=True,ensure_ascii=False) for i in validate(checkpoint)['issues']}
    new_issues=[i for i in checked['issues'] if json.dumps(i,sort_keys=True,ensure_ascii=False) not in old_issues]
    if new_issues:raise ValueError('New validation violations '+str(new_issues))
    validate_exact_views(after,viewplans,native,data['view-elements.csv'],data['view-relationships.csv'])
    by_code={p['value']:o for o in after['objects'] for p in o['properties'] if p['key']=='ID'}
    for r in data['elements.csv']+data['relationships.csv']:
        if r['action']=='defer':
            if r['id'] in by_code:raise ValueError('Deferred object exists')
            continue
        if r['id'] not in by_code:
            if not any(r['id']==b.get('id') for b in native['rejected']):raise ValueError('Unexpected missing semantic object '+r['id'])
            continue
        obj=by_code[r['id']];props={p['key']:p['value'] for p in obj['properties']}
        if any(not props.get(k) for k in REQUIRED) or props.get('claim_ids')!=r['claim_ids']:raise ValueError('New evidence properties missing')
        if props['Статус']!=r['status'] or props['Состояние архитектуры']!='AS-IS':raise ValueError('Status/state mismatch')
    accumulative={};acc_maps={}
    for name,key in [('product-discovery.csv','candidate_id'),('cases.csv','case_id')]:
        dest=ROOT/'research'/name;fields,incoming=rows(MATERIALS/name)
        if dest.exists():old_fields,existing=rows(dest)
        else:old_fields,existing=fields,[]
        if old_fields!=fields:raise ValueError('Accumulation schema mismatch')
        cumulative,remap=merge_accumulative(existing,data[name],key);accumulative[name]=(fields,cumulative);acc_maps[name]=remap
    if digest(working)!=before_hash or digest(baseline)!=EXPECTED or digest(original)!=EXPECTED or digest(checkpoint)!=checkpoint_hash:raise ValueError('Concurrent source modification')
    Path(cfg['output']).replace(working)
    save_csv(ROOT/'research/sources.csv',sf,new_sources);save_csv(ROOT/'research/claims.csv',cf,new_claims)
    archive=ROOT/'architecture/stakeholders';archive.mkdir(parents=True,exist_ok=True)
    for name in ['stakeholders.csv','stakeholder-interests.csv','stakeholder-matrix.csv']:
        save_csv(archive/name,rows(MATERIALS/name)[0],data[name])
    (ROOT/'architecture/stakeholders.md').write_bytes((MATERIALS/'research.md').read_bytes())
    for name,(fields,records) in accumulative.items():save_csv(ROOT/'research'/name,fields,records)
    export=ROOT/'exports/task-003';export.mkdir(parents=True,exist_ok=True)
    for p in native['exports']:shutil.copy2(p,export/Path(p).name)
    matrix_artifacts(data)
    write_json(ROOT/'reports/task-003-native.json',native);write_json(ROOT/'reports/task-003-inventory.json',inventory(working))
    write_json(ROOT/'reports/task-003-validation.json',checked)
    result={'status':'PASS','working_sha256':digest(working),'baseline_sha256':EXPECTED,'checkpoint_sha256':checkpoint_hash,'backup':backup_receipt,
      'counts':after['counts'],'previous_objects_preserved':len(concepts(read_model(checkpoint))),'dependencies':dependencies,'blocked':blocked,
      'new_violations':new_issues,'overall_validation':checked['validation_status'],'historical_errors':checked['errors'],'historical_warnings':checked['warnings'],
      'byte_identical_to_previous_run':before_hash==digest(working),'source_mapping':source_map,'claim_mapping':claim_map,'accumulative_mapping':acc_maps,
      'registry_counts':{'sources':len(new_sources),'claims':len(new_claims)},'accumulative_counts':{k:len(v[1]) for k,v in accumulative.items()},
      'view_plans':viewplans,'material_sha256':{p.name:digest(p) for p in MATERIALS.iterdir() if p.is_file()}}
    write_json(ROOT/'reports/task-003-result.json',result)
    print(json.dumps({k:result[k] for k in ['status','counts','registry_counts','accumulative_counts','byte_identical_to_previous_run','new_violations']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
