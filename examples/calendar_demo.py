"""Synthetic monthly cash-flow example; million RUB, no tax, not a production solver."""
import json
from pathlib import Path
from decimal import Decimal as D
# First year already paid (sunk). Renewal at start of month 13/25, cash time 12/24.
# Cancellation notice must be sent by end of month 10/22; in this example only after verified full migration.
RATE=D('0.15'); ANNUAL_OLD=D('18'); PE=D('4'); CAPEX=D('5'); MARGIN_AND_NEW=D('3')
def evaluate(cutover,unknown=False,permitted=True,budget=D('5')):
    if cutover is None:
        return {'cutover_month':None,'eligible':True,'avoided_renewals':[],'npv':0.0}
    if not permitted or unknown or CAPEX>budget:
        return {'cutover_month':cutover,'eligible':False,'avoided_renewals':[],'npv':None}
    cash={t:D(0) for t in range(37)}
    cash[cutover]-=CAPEX
    for t in (0,12,24):cash[t]-=PE
    avoided=[]
    for t in (12,24):
        if cutover<=t-2:
            cash[t]+=ANNUAL_OLD;avoided.append(t+1)
    for t in range(cutover+1,37):cash[t]-=MARGIN_AND_NEW/12
    npv=sum(v/(1+RATE)**(D(t)/12) for t,v in cash.items())
    return {'cutover_month':cutover,'eligible':True,'avoided_renewals':avoided,'npv':round(float(npv),6)}
rows=[evaluate(t) for t in (None,1,10,11,22)]
best=max(rows,key=lambda r:r['npv'])
assert best['cutover_month']==10
assert rows[1]['avoided_renewals']==[13,25]==rows[2]['avoided_renewals']
assert rows[3]['avoided_renewals']==[25]
assert not evaluate(10,unknown=True)['eligible']
assert not evaluate(10,permitted=False)['eligible']
assert not evaluate(10,budget=D('4'))['eligible']
result={'scenarios':rows,'best_of_listed':best,'unknown_dependency':evaluate(10,unknown=True),'contract_forbids':evaluate(10,permitted=False),'budget_exceeded':evaluate(10,budget=D('4')),'assumptions':'All clients transferred, only after verification can notice be given. Old licence fully prepaid for first year, no refund. No automatic changes. Only listed alternatives compared.'}
expected=Path(__file__).with_name('calendar-expected-results.json')
if expected.exists():assert json.loads(expected.read_text())==result
print(json.dumps(result,ensure_ascii=False,indent=2))
