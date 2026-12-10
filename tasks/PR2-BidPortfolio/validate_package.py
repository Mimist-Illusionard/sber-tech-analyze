"""Validate research package, not ArchiMate metamodel/runtime. Python 3.8+ stdlib."""
from pathlib import Path
from collections import Counter
from decimal import Decimal as D
import argparse,csv,json,hashlib,subprocess,sys,xml.etree.ElementTree as ET
p=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--model',type=Path);args=parser.parse_args()
def rows(name):
 with (p/'registers'/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def split(s):return set(s.split(';')) if s else set()
def index(rs,k):
 idx={r[k]:r for r in rs};assert len(idx)==len(rs),k;return idx
req=index(rows('requirements.csv'),'id');br=index(rows('business-requirements.csv'),'id');cf=index(rows('components-functions.csv'),'component_id');fn=index(list(cf.values()),'function_id');tr=index(rows('traceability.csv'),'requirement_id');src=index(rows('sources.csv'),'source_id');cm=index(rows('core-mechanisms.csv'),'mechanism_id');reuse=index(rows('reuse-existing.csv'),'archi_id');compare=index(rows('comparison.csv'),'solution')
assert len(req)==26 and len(br)==6 and len(cf)==len(fn)==7 and len(cm)==4 and len(reuse)==12
assert Counter(r['moscow'] for r in req.values())=={'Must':18,'Should':7,'Could':1}
assert Counter(k.split('-')[1][:2] if 'NFR' not in k else 'NFR' for k in req)=={'FR':16,'NFR':8,'IR':2}
assert set(tr)==set(req)
for i,r in req.items():
 assert D(r['score'])==sum(D(r[k])*w for k,w in zip(['value_25','core_20','safety_20','innovation_15','dependency_10','stakeholder_10'],[25,20,20,15,10,10]))/100,i
 assert split(r['business_requirements'])<=set(br) and split(r['components'])<=set(cf) and split(r['functions'])<=set(fn),i
 assert {cf[c]['function_id'] for c in split(r['components'])}==split(r['functions']),i
 t=tr[i]
 assert (r['business_requirements'],r['functions'],r['components'],r['moscow'],r['acceptance'])==(t['business_requirements'],t['function_ids'],t['component_ids'],t['priority'],t['acceptance']),i
 assert r['rationale'] and r['acceptance'] and r['status']=='P' and r['architecture']=='TO-BE'
for r in cm.values():
 assert split(r['requirements'])<=set(req) and split(r['components'])<=set(cf) and split(r['functions'])<=set(fn)
 assert {cf[c]['function_id'] for c in split(r['components'])}==split(r['functions'])
for r in compare.values():assert split(r['source_ids'])<=set(src)
for r in reuse.values():assert split(r['components'])<=set(cf)
contract=json.loads((p/'registers/view-contract.json').read_text())
assert set(contract['visible_required_requirements'])<=set(req)
assert set(contract['mechanisms'])==set(cm)
assert set(contract['components'])==set(cf) and set(contract['functions'])==set(fn)
assert set(contract['required_competitors'])<=set(compare)
assert contract['new_product_views_max']==1
for s in ('optimize_demo.py','commitment_gate_demo.py'):
 subprocess.run([sys.executable,str(p/'examples'/s)],check=True,stdout=subprocess.DEVNULL)
print(f'PASS: {len(req)} requirements, {len(br)} BR, {len(cf)} C/F, {len(cm)} mechanisms, {len(compare)} comparisons, {len(src)} sources, {len(reuse)} reuse entries; scores, links, both demos.')
if args.model:
 raw=args.model.read_bytes();root=ET.fromstring(raw);elements={e.get('id'):e for e in root.iter('element')};base=json.loads((p/'registers/baseline.json').read_text());same=hashlib.sha256(raw).hexdigest()==base['sha256'];print('Model matches original baseline:',same)
 for i,r in reuse.items():
  e=elements[i];assert e.get('name')==r['name'],i
  assert e.get('{http://www.w3.org/2001/XMLSchema-instance}type').split(':')[-1]==r['type'],i
  props={x.get('key'):x.get('value') for x in e.findall('property')};assert props['ID']==r['model_property_ID'] and props['Статус']==r['existing_status'],i
 print('PASS: 12 UUID/name/type/ID/status checks in provided model. If live model changed, inspect differences before editing.')
else:print('NOT RUN: live model UUID check (pass --model path).')
print('NOT RUN: Archi GUI, metamodel, navigation, visual layout, live market or production tests.')
