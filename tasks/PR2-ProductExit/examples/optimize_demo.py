"""Малый проверяемый перебор, млн руб. Не промышленный оптимизатор."""
from itertools import product
import json
from pathlib import Path
rate=.15; years=3; fixed=12; license=4; budget=5
# name, options(name, upfront, annual margin loss/new cost, old_dependency, permitted)
cohorts=[('A',[('keep',0,0,True,True),('migrate',2,1.2,False,True)]),('B',[('keep',0,0,True,True),('migrate',1,.8,False,True)]),('C',[('keep',0,0,True,True),('preserve_terms',2,1,False,True),('force_change',0,0,False,False)])]
def evaluate(unknown=False):
 rows=[]
 for combo in product(*(c[1] for c in cohorts)):
  if not all(c[4] for c in combo):continue
  capex=sum(c[1] for c in combo)
  if capex>budget:continue
  names=[c[0] for c in combo]; baseline=all(n=='keep' for n in names)
  retire=not unknown and not any(c[3] for c in combo)
  annual=(fixed if retire else 0)-sum(c[2] for c in combo)-(0 if baseline else license)
  npv=-capex+sum(annual/(1+rate)**t for t in range(1,years+1))
  rows.append(dict(options=names,retire=retire,upfront=capex,annual=round(annual,6),npv=round(npv,6)))
 return sorted(rows,key=lambda x:x['npv'],reverse=True)
normal=evaluate(); unknown=evaluate(True)
assert normal[0]['options']==['migrate','migrate','preserve_terms']
assert normal[0]['annual']==5
assert abs(normal[0]['npv']-6.416126)<.00001
assert unknown[0]['options']==['keep']*3
assert not next(x for x in normal if x['options']==['migrate','migrate','keep'])['retire']
result={'normal':normal,'unknown_dependency':unknown,'notes':'Synthetic; baseline without PE license represents no project. No illegal transitions allowed. No consent automation.'}
expected=Path(__file__).with_name('expected-results.json')
if expected.exists():assert json.loads(expected.read_text())==result
print(json.dumps(result,ensure_ascii=False,indent=2))
