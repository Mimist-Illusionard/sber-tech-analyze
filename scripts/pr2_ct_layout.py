"""Exactly two new views; existing hubs receive native navigation docks only."""
import re
from collections import defaultdict
from task007_common import *
from pr2_ct_prepare import PACK,OUT,MAT,CHECKPOINT,CT_VIEW
from inventory_model import inventory

def main():
    cfg=load_json(MAT/'data.json');inv=inventory(CHECKPOINT);oi={o['id']:o for o in inv['objects']}
    oldviews={o['id']:o for o in inv['objects'] if o['category']=='views'}
    rels={r['id']:r for r in cfg['relationships']}
    root={'id':'EA-00','name':'EA-00. Единая архитектурная карта СберТеха','cards':[],'notes':[],'links':[],'refs':[]}
    ct={'id':'CT-VIEW','name':CT_VIEW,'cards':[],'notes':[],'links':[],'refs':[]}
    def card(v,key,x,y,w,h,slot=None):
        slot=slot or key;v['cards'].append({'key':key,'slot':slot,'rect':[x,y,w,h]});return slot
    def note(v,slot,text,x,y,w,h,size=16):v['notes'].append({'slot':slot,'text':text,'rect':[x,y,w,h],'size':size})
    def link(v,rid,s,t,route=None,label='',anchor=None):
        row={'id':rid,'source_slot':s,'target_slot':t,'label':label}
        if route:row['route']=route
        if anchor:row['source_anchor']=anchor
        v['links'].append(row)
    def ref(v,slot,target,x,y,w=1000,h=105):v['refs'].append({'slot':slot,'target':target,'rect':[x,y,w,h]})
    note(root,'title','EA-00 · Единая архитектурная карта СберТеха\nAS-IS 09.12.2026 · навигация обновлена 10.12.2026 · двойной щелчок по View Reference открывает вид',30,20,4380,115,23)
    card(root,'NAV-ENTERPRISE',40,180,820,115)
    card(root,cfg['groups'][0],940,180,2000,115)
    ref(root,'ct','CT-VIEW',3180,180,1180,115)
    nav=records(PACK/'registers/navigation-plan.csv');hubs={r['hub_id']:oldviews[r['hub_id']] for r in nav}
    assigned=set();codes=[2,3,4,5,6,7,8,9,10,11,12,18]
    for i,(group,code) in enumerate(zip(cfg['groups'][1:],codes)):
        matches=[o for o in hubs.values() if re.match(r'^EA-05\.'+str(code)+r'(?:[a-z]|\.)',o['name'])]
        if not matches:matches=[o for o in oldviews.values() if re.match(r'^EA-05\.'+str(code)+r'(?:[a-z]|\.)',o['name'])]
        target=sorted(matches,key=lambda o:o['name'])[0];assigned.add(target['id'])
        x=40+(i%4)*1100;y=380+(i//4)*500
        card(root,group,x,y,1040,95)
        candidates=[]
        if i==0:candidates=[cfg['reuse'][k] for k in ['GITVERSE','PA-PRD-074','PA-PRD-058']]
        elif i==1:candidates=[cfg['reuse']['PA-PRD-077'],cfg['reuse']['PA-PRD-044']]
        elif i==2:candidates=[cfg['reuse']['PA-PRD-010']]
        else:
            for o in target['occurrences']:
                obj=oi.get(o.get('element'))
                if obj and obj['type']!='Grouping' and obj['id'] not in [d.get('xml_id') for d in []]:
                    key='NAV-EXAMPLE-'+obj['id'];candidates.append(key)
                    if key not in cfg['labels']:
                        cfg['dependencies'].append({'id':key,'xml_id':obj['id'],'type':obj['type'],'name':obj['name']})
                        cfg['labels'][key]={'name':obj['name'],'status':{p['key']:p['value'] for p in obj['properties']}.get('Статус','U')}
                if len(candidates)>=2:break
        width=320 if len(candidates)==3 else 500
        for j,key in enumerate(candidates):card(root,key,x+j*(350 if len(candidates)==3 else 540),y+125,width,160,'example:'+str(i)+':'+str(j))
        ref(root,'direction:'+str(i),target['id'],x,y+310,1040,115)
    note(root,'enterprise','Контекст предприятия, стратегия, организация, сервисы и межпродуктовые связи',40,1900,4350,70,20)
    remaining=[o for uuid,o in hubs.items() if uuid not in assigned]
    for i,o in enumerate(sorted(remaining,key=lambda o:o['name'])):ref(root,'hub:'+o['id'],o['id'],40+(i%5)*880,2000+(i//5)*160,820,120)
    end=2000+((len(remaining)+4)//5)*160
    card(root,'NAV-CONSULTING',40,end+50,900,140)
    note(root,'legend','Портфель не равен внутреннему ИТ-ландшафту. I — исследовательская интерпретация; P/H — проект и гипотезы.\n12 направлений используют существующие Grouping и UUID. Связи на этой карте — только нативные View References; предметные отношения не придуманы.\nПолный состав и нерешённые записи — локальный поисковый индекс (430 PRD). Партнёрские, внутренние и исторические контексты разнесены.',1030,end+50,3350,160,17)
    # Existing view docks are anchored strictly below the old geometry, with no moves.
    docks=[]
    grouped=defaultdict(list)
    for row in nav:
        if row['from_view']!='EA-00':grouped[row['from_view']].append(row['target_view'])
    for hub in sorted(hubs):
        old=oldviews[hub]
        bottom=max((float(o['bounds']['y'])+float(o['bounds']['height']) for o in old['occurrences'] if o['bounds']),default=0)
        p={'xml_id':hub,'id':'NAV-DOCK-'+hub,'cards':[],'notes':[],'links':[],'refs':[]}
        y=int(bottom)+180
        note(p,'title','Навигация EA-00 · исходные элементы и координаты выше сохранены',30,y,2220,70,18)
        ref(p,'back','EA-00',30,y+90,2160,95)
        for i,target in enumerate(sorted(set(grouped[hub]),key=lambda k:oldviews[k]['name'])):
            block=i//12;local=i%12
            ref(p,'target:'+target,target,30+(local%4)*560,y+240+block*560+(local//4)*150,520,115)
        docks.append(p)
    # ChangeTwin: separate lanes, not a collection of separate views.
    note(ct,'title','TO-BE · ПР №2 · ChangeTwin v1.0 — риск-ориентированная проверка изменений\nP — проект; H — предполагаемый процесс/интеграция; существующие UUID и статусы AS-IS сохранены',30,20,5330,120,23)
    for i in range(7):card(ct,f'CT-ST{i+1:02}',40+i*760,190,700,140)
    card(ct,'CT-DRV01',40,390,960,135);card(ct,'CT-ASM01',40,565,960,140)
    link(ct,'CT-R-PROBLEM','CT-DRV01','CT-ASM01')
    link(ct,'CT-R-INTEREST','CT-ST01','CT-DRV01')
    for i in range(3):card(ct,f'CT-VAL{i+1:02}',1260+i*1350,400,1200,160)
    note(ct,'commercial','Ценность и коммерческая гипотеза: внутренний пилот → модуль Works/Orchestra R → самостоятельная поставка только при подтверждённом спросе.\nНе универсальный симулятор; не автономная AI-система; существующие CI/CD, тесты и deployment не заменяются.',1260,610,3940,110,18)
    for i in range(5):card(ct,f'CT-BR{i+1:02}',40+i*1060,780,1000,130)
    link(ct,'CT-R-MOTIVE','CT-ASM01','CT-BR01')
    note(ct,'requirements','Ключевые требования: 9 Must + 3 Should. Полные 26 требований и вся трассировка сохранены в модели и реестре.',40,960,5260,65,21)
    keyreq=['CT-FR02','CT-FR04','CT-FR05','CT-FR06','CT-FR08','CT-FR10','CT-FR12','CT-NFR01','CT-NFR06','CT-NFR04','CT-FR15','CT-IR02']
    for i,key in enumerate(keyreq):card(ct,key,40+(i%6)*890,1050+(i//6)*190,830,145)
    note(ct,'process-head','Референсный процесс заказчика [H]: стандартный CI всегда; анализ асинхронный; защищённый выпуск проверяет обязательные результаты',40,1450,5260,75,20)
    coords={'CT-EVT01':[40,1610,430,150],'CT-BP01':[610,1560,520,145],'CT-BP02':[610,1810,520,145],
        'CT-BP03':[1250,1810,490,145],'CT-BP04':[1910,1550,700,145],'CT-BP05':[1910,1750,700,145],
        'CT-BP06':[1910,1950,700,145],'CT-BP07':[1910,2150,700,160],
        'CT-BP08':[2930,1800,520,175],'CT-BP09':[3590,1800,520,175],'CT-BP10':[4250,1800,470,175],'CT-BP11':[4870,1800,470,175]}
    for key,rect in coords.items():card(ct,key,*rect)
    for r in cfg['relationships']:
        if r['id'].startswith('CT-R-PROC-'):
            s,d=r['source_id'],r['target_id'];route=None
            if s=='CT-BP03':
                target=coords[d];route=[[1810,1882],[1810,target[1]+target[3]/2]]
            elif d=='CT-BP08':
                src=coords[s];route=[[2770,src[1]+src[3]/2],[2770,1887]]
            elif s=='CT-BP01':route=[[1190,1632],[1190,1540],[4485,1540],[4485,1740]]
            link(ct,r['id'],s,d,route)
    note(ct,'risk-policy','L0: 5–30 с, SKIP только дополнительных испытаний. L1: 1–5 мин. L2: 5–30 мин. L3: отдельная репетиция (проектные цели).\nINCONCLUSIVE / STALE / обязательная проверка не выполнена → эскалация или повторная оценка. Unknown и превышение бюджета никогда не означают PASS.',40,2330,5290,110,18)
    for key,x,w in [('CT-PROD01',40,870),('CT-CAP01',1020,870),('CT-SVC01',2060,950),('CT-SVC02',3190,950),('CT-SVC03',4320,1010)]:card(ct,key,x,2500,w,155)
    for i in range(1,4):
        target=f'CT-SVC{i:02}';x={1:2535,2:3665,3:4825}[i]
        link(ct,f'CT-R-OFFER-{i}','CT-PROD01',target,[[475,2470-i*8],[x,2470-i*8]])
    card(ct,'CT-APP01',40,2760,5290,120)
    note(ct,'control','C01–C05: управляющий контур · C06: оркестрация существующих инструментов в изоляции · C07: доказательства и статус. Семь логических частей, не семь обязательных микросервисов.',40,2690,5290,60,18)
    for i in range(7):
        x=40+i*760;c=f'CT-C{i+1:02}';f=f'CT-F{i+1:02}';d=f'CT-D{i+1:02}'
        card(ct,c,x,3020,700,150);card(ct,f,x,3260,700,155);card(ct,d,x,3550,700,155)
        link(ct,'CT-R-PART-'+c,'CT-APP01',c,[[x+350,2950]],anchor=[(x+350-40)/5290,1.0])
        link(ct,'CT-R-ASSIGN-'+c,c,f)
        access_id=f'CT-R-DATA-{i+1}-{i+1}'
        if access_id in rels:link(ct,access_id,f,d)
    # Requirement-to-function meaning is visible without drawing the entire many-to-many matrix.
    link(ct,'CT-R-CT-F05-CT-FR10','CT-F05','CT-FR10',[[3430,3470],[5420,3470],[5420,1122]])
    link(ct,'CT-R-CT-F04-CT-NFR06','CT-F04','CT-NFR06',[[2670,3500],[5490,3500],[5490,1220],[2235,1220]])
    note(ct,'data-note','Данные и правила версионируются. Ключ актуальности: digest артефакта + зависимости + правило + тест + схема + среда + исходное состояние + политика.\nЗарегистрированный инвариант задаёт владелец, ChangeTwin не придумывает ожидаемый бизнес-результат. Полная Access/Realization-трассировка — в модели.',40,3770,5290,115,18)
    note(ct,'reuse-head','Существующие продукты AS-IS по UUID; стрелки ниже — только H / TO-BE. Повторные карточки Cxx являются теми же семью компонентами.',40,3930,5290,65,20)
    for i,bay in enumerate(cfg['bays']):
        x=40+(i%3)*1790;y=4060+(i//3)*250
        oldslot='reuse:'+str(i);ctslot='ct:'+str(i)
        card(ct,bay['asis'],x,y,720,160,oldslot);card(ct,bay['ct'],x+1020,y,700,160,ctslot)
        source=oldslot if bay['source']==bay['asis'] else ctslot;target=ctslot if source==oldslot else oldslot
        link(ct,bay['relation'],source,target,label='H · интерфейс не подтверждён')
    optional=[cfg['reuse'][k] for k in ['PA-PRD-044','PA-PRD-281','PA-PRD-077','PA-PRD-057']]
    for i,key in enumerate(optional):card(ct,key,40+i*1340,4850,1270,145,'context:'+str(i))
    note(ct,'comparison','Границы/сравнение: DPM — конвейер и QG; SyTester — исполнение заданных тестов; SynAI/WLDT — нагрузка; GigaCode — необязательный помощник.\nAntithesis — близкий мировой аналог. Гипотеза отличия: композиция риск-ориентированных переходных испытаний из существующих проверок в явном бюджете. Преимущество не доказано.',40,5060,5290,155,18)
    note(ct,'scenario','Иллюстративный кейс (не дефект СберТеха): Payment v1 использует orderID, v2 — orderID:attemptID. После записанного платежа задержать Kafka ack, обновить, повторить событие.\nПроверить: суммарное списание ≤ суммы заказа, смешанные версии, rollback и незавершённые операции. Только синтетическая изолированная среда, реальные платежи/production-записи запрещены.\nЭксперимент A–D: качественный CI+review+контракты; +selection; +transition/deterministic baseline; +ChangeTwin. Интервью и продуктовые испытания не выполнены.',40,5270,5290,165,18)
    note(ct,'quality','Качество — проектные цели: recall критических MR ≥95%; обнаружение заложенных дефектов ≥90%; ложные блокировки ≤5%; p95 анализа ≤30 с; 0 запрещённых воздействий.\nРаздельно измерять unknown, стоимость правил/сценариев и ресурсы. Could CT-FR16: отраслевые шаблоны, ручное утверждение.\nСценарные финансы, не фактические затраты/экономия: разработка 16,2 млн + пилот 4,5 млн = 20,7 млн руб.; условный эффект клиента 8,2 млн, TCO 4,2 млн, ROI 95,24%. Проверка спроса и TCO обязательна.',40,5490,5290,175,18)
    ref(ct,'back','EA-00',40,5710,5290,100)
    cfg.update(views=[root,ct],navigation_docks=docks)
    save_json(MAT/'build.json',cfg)
    save(MAT/'view-elements.csv',csv_data([{'view_id':v['id'],'element_id':key} for v in [root,ct] for key in sorted({c['key'] for c in v['cards']})]))
    save(MAT/'view-relationships.csv',csv_data([{'view_id':v['id'],'relationship_id':l['id']} for v in [root,ct] for l in v['links']]))
    print('Two views planned; native navigation docks:',len(docks),'CT occurrences',len(ct['cards']))

if __name__=='__main__':main()
