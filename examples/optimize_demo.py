"""Synthetic exact enumeration, amounts in million RUB. No dependencies."""
from decimal import Decimal as D
from itertools import product
import json
from pathlib import Path

def evaluate(q, risk_limit=D('1'), reserve_budget=D('0.3'), existing_teams=0, forbidden=()):
    p=D('0.4'); assert 0<=q<=p
    scenarios=[((0,0),D('0.2')+q),((1,0),p-q),((0,1),p-q),((1,1),q)]
    assert sum(v for _,v in scenarios)==1
    variants=[]
    for a,b,r in product((0,1),repeat=3):
        if a and 'A' in forbidden or b and 'B' in forbidden:continue
        cost=D('0.3')*r
        if cost>reserve_budget:continue
        ev=-cost; risk=D(0)
        for (wa,wb),prob in scenarios:
            won=a*wa+b*wb; shortage=existing_teams+won>1+r
            if shortage:risk+=prob
            ev+=prob*(D(3)*won-D(4)*int(shortage))
        if risk<=risk_limit:
            variants.append(dict(a=a,b=b,reserve=r,expected=str(ev.quantize(D('.01'))),risk=str(risk.quantize(D('.01')))))
    return sorted(variants,key=lambda x:(D(x['expected']),-D(x['risk']),-x['reserve'],x['a']),reverse=True)

def main():
    base=evaluate(D('.16'))
    no_res=next(x for x in base if x['a']==x['b']==1 and x['reserve']==0)
    constrained=evaluate(D('.16'),D('.10'))
    blocked=evaluate(D('.16'),D('.10'),D('0'))
    forbidden=evaluate(D('.16'),forbidden=('B',))
    occupied=evaluate(D('.16'),D('0'),D('0'),existing_teams=1)
    cash=[0]+[3-4*m for m in range(1,6)]+[30-24]
    result={'expected_both_no_reserve':no_res['expected'],'best':base[0],'best_risk_limit_10pct':constrained[0],'best_no_reserve_budget':blocked[0],'best_b_forbidden':forbidden[0],'best_existing_capacity_full':occupied[0],'same_expected_load':'0.80','joint_risks':['0.00','0.16','0.40'],'reserve_threshold':'0.075','cash_end_months':cash,'max_end_month_cash_deficit':-min(cash),'contract_profit':cash[-1]}
    assert base[0]['expected']=='2.10' and no_res['expected']=='1.76'
    assert constrained[0]['reserve']==1 and blocked[0]['a']+blocked[0]['b']==1
    assert forbidden[0]['b']==0 and occupied[0]['a']==occupied[0]['b']==0
    assert min(cash)==-17 and cash[-1]==6
    for q in (D(0),D('.16'),D('.4')):
        x=next(x for x in evaluate(q) if x['a']==x['b']==1 and x['reserve']==0)
        assert D(x['risk'])==q
    expected=Path(__file__).with_name('expected-results.json')
    if expected.exists():assert result==json.loads(expected.read_text(encoding='utf-8'))
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
