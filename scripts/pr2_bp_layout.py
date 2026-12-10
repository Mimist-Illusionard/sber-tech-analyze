"""One comprehensive BidPortfolio view and one appended EA-00 native reference."""
from task007_common import *
from pr2_bp_prepare import MAT,VIEW,OUT

def main():
    cfg=load_json(MAT/'data.json')
    pe={'id':'BP-VIEW','name':VIEW,'cards':[],'notes':[],'links':[],'refs':[]}
    nav={'id':'EA-00','name':next(d['name'] for d in cfg['dependencies'] if d['id']=='EA-00'),'cards':[],'notes':[],'links':[],
        'refs':[{'slot':'bidportfolio','target':'BP-VIEW','rect':[5660,180,1180,115]}]}
    def card(k,x,y,w,h,slot=None,label=None):
        r={'key':k,'slot':slot or k,'rect':[x,y,w,h]}
        if label:r['label']=label
        pe['cards'].append(r)
    def note(slot,text,x,y,w,h,size=18):pe['notes'].append({'slot':slot,'text':text,'rect':[x,y,w,h],'size':size})
    def link(k,s,t,label=' ',route=None):
        r={'id':k,'source_slot':s,'target_slot':t,'label':label}
        if route:r['route']=route
        pe['links'].append(r)
    note('title','TO-BE · PR2-BP · BidPortfolio v1.0 — оптимизация коммерческих обязательств\nP = проект; H = непроверенная интеграция; AS-IS объекты сохраняют прежние статусы. Не MVP, не достигнутые показатели.',30,20,5530,95,24)
    for i in range(8):card(f'BP-ST{i+1:02}',40+i*690,140,640,100)
    card('BP-DRV01',40,290,1300,110);card('BP-AS01',1420,290,1900,110);card('BP-VAL01',3410,290,2120,110)
    link('BP-R-ASSESS','BP-AS01','BP-DRV01')
    for i in range(6):card(f'BP-BR{i+1:02}',40+i*920,450,860,130)
    visible=cfg['contract']['visible_required_requirements']+['BP-FR14']
    for i,k in enumerate(visible):card(k,40+i*610,660,575,150)
    for i in range(3):card(f'BP-CON{i+1:02}',40+i*1840,870,1780,95)
    note('business','02 · Бизнес-решение: потенциальные заявки + действующие обязательства → совместные сценарии → человек → gate → внешняя подача',40,1020,5490,65,21)
    for i in range(7):card(f'BP-BP{i+1:02}',40+i*790,1140,740,150)
    for i in range(6):link(f'BP-R-PROC-{i+1}',f'BP-BP{i+1:02}',f'BP-BP{i+2:02}')
    for i in range(3):
        card(f'BP-ROLE{i+1:02}',40+(i+3)*790,1380,740,100)
        link(f'BP-R-ROLE-{i+1}',f'BP-ROLE{i+1:02}',f'BP-BP{i+4:02}')
    note('business-baseline','Решения: участвовать / не участвовать / отложить / изменить разрешённые условия. Человек утверждает; внешнее исполнение — CRM / ЭТП / ERP.\nGate перед подачей повторно проверяет версию снимка, ликвидность и доступность; атомарно регистрирует обязательство/резерв в авторитетном реестре.\nSTALE → пересчёт и повторное согласование; параллельные решения не используют один резерв дважды. Unknown внешней подачи → сверка, резерв не снимать.\nGate не заменяет закупочный регламент; независимую ручную подачу вне интеграции невозможно автоматически исключить.',40,1530,5490,150,18)
    note('app','03 · Приложение и функции — 7 логических компонентов; архитектурная декомпозиция не предписывает 7 микросервисов',40,1720,5490,65,21)
    card('BP-PROD01',40,1840,1750,110);card('BP-APP01',1880,1840,2280,110);card('BP-CAP01',4250,1840,1280,110)
    for i,desc in enumerate(['F01–F04 → оценка коммерческих возможностей','F05, F06 → оптимизация портфеля','F07 → контроль принятия обязательств'],1):
        card(f'BP-SVC{i:02}',40+(i-1)*1840,2010,1780,95,label=f'BP-SVC{i:02} [P]\n'+cfg['labels'][f'BP-SVC{i:02}']['name']+'\n'+desc)
    for i in range(7):
        card(f'BP-C{i+1:02}',40+i*790,2200,740,105)
        card(f'BP-F{i+1:02}',40+i*790,2400,740,115)
        link(f'BP-R-ASSIGN-BP-C{i+1:02}',f'BP-C{i+1:02}',f'BP-F{i+1:02}')
    for i,m in enumerate(cfg['mechanisms']):
        note(m['mechanism_id'],m['mechanism_id']+' · '+m['name']+'\n'+m['components']+' / '+m['functions']+'\nРезультат: '+m['output']+'\n'+m['acceptance'],40+i*1380,2610,1320,220,17)
    for i in range(3,7):link(f'BP-R-FLOW-{i}',f'BP-F{i:02}',f'BP-F{i+1:02}')
    note('data','04 · Данные: действующие и условные обязательства; резерв до исхода; прибыль и ликвидность. Это типы записей, не реальные клиенты.',40,2890,5490,65,21)
    for i in range(8):card(f'BP-D{i+1:02}',40+i*690,3030,640,130)
    for i,j in [(1,2),(2,3),(3,4),(5,6),(6,7),(7,8)]:link(f'BP-R-CHAIN-{i}-{j}',f'BP-D{i:02}',f'BP-D{j:02}')
    for i in range(4):card(f'BP-D{i+9:02}',40+i*1380,3250,1320,115)
    for i,j in [(9,10),(10,11),(11,12)]:link(f'BP-R-CHAIN-{i}-{j}',f'BP-D{i:02}',f'BP-D{j:02}')
    note('joint-risk','СИНТЕТИЧЕСКИЙ ПРИМЕР · p(A)=p(B)=0,4; q=P(A∩B) ∈ [0; 0,4]. При любом q средняя загрузка одной команды 80%, но риск дефицита q.\nСовместные исходы: обе q; только A / только B по 0,4−q; ни одной 0,2+q. Независимость даёт q=0,16; она не принимается автоматически.\nРезерв и участие выбираются ДО исхода; recourse — после. Нельзя использовать будущий выигрыш при выборе или убирать действующий договор.',40,3420,2680,165,18)
    note('reserve-cash','Две заявки: маржа 3 млн ₽ каждая, ущерб совместного выигрыша без резерва 4 млн, резерв до исхода 0,3 млн независимо от выигрыша.\nБез резерва E=2,4−0,16×4=1,76 млн; с подтверждённым резервом E=2,10 млн; одна заявка E=1,2 млн. Порог q=0,075.\nПри риск-лимите 10% и отсутствии бюджета на резерв допустима только одна заявка. При полностью занятой команде — ни одной при тех же запретах.',2790,3420,2740,165,18)
    note('gate-cash','ПРИБЫЛЬ И ЛИКВИДНОСТЬ: контракт 30 млн, расходы 4 млн/мес ×6, аванс 3 млн, остаток оплаты в месяце 6. Прибыль 6 млн, дефицит на конец месяца 5 — 17 млн.\nОбязательства по периодам + ресурсные/договорные ограничения + стоимость финансирования и невозвратного резерва → допустимость. Timeout / gap / неизвестность сохраняются.\nGATE: draft → approved_pending_submission → submitted / unknown → awarded / lost → contracted / released только по подтверждённому основанию.\nКлюч идемпотентности связан с payload; другой payload → KEY_CONFLICT. Нет распределённой атомарности с произвольной ЭТП; нужны outbox/reconciliation или эквивалент.',40,3640,5490,175,18)
    note('reuse','05 · Повторное использование AS-IS по UUID — существование объекта не доказывает интеграцию. Все новые связи ниже H / TO-BE.',40,3860,5490,65,21)
    for i,b in enumerate(cfg['bays']):
        col=i%3;row=i//3;x=40+col*1840;y=3990+row*205
        card(b['asis'],x,y,730,130,'reuse:'+str(i))
        card(b['bp'],x+1050,y,730,130,'pe:'+str(i))
        link(b['relation'],'reuse:'+str(i),'pe:'+str(i),'H · интерфейс не подтверждён')
    note('reuse-boundary','Works::Projects уже поддерживает инициативы, ресурсные планы, резервы, портфель и бюджеты; не утверждаем, что он работает только с утверждёнными проектами.\nProduct Pricing / Product360 — цена и каталог; PRD-367 — alias Product Pricing, не новый объект. Synapse PRD-029 — Grouping, НЕ исполнитель; API Mesh PRD-031 — System Software.\nСуществующие UUID и I/F/H/U не изменены. Каналы, полномочия и API — H до проверки. Dictionaries / One Report / Synapse Grouping сохранены в reuse mapping без вымышленных связей.',40,4650,5490,150,18)
    note('competitor-a','РОССИЯ · Works::Projects: ресурсы, резервы, инициативы и бюджеты; Product Pricing / Product360: условия и каталог.\nTimetta PPM/PSA: будущие продажи/проекты, ресурсы и финансы. 1С:ERP+PM / PM КОРП: отбор, портфель, казначейство.\nOptimacros: оптимизация ресурсов, финансов и cash flow; возможна индивидуальная настройка. Контур.Закупки / Seldon: тендерная аналитика.',40,4870,2680,170,18)
    note('competitor-b','МИР · Certinia / Kantata / Deltek: будущая потребность и ресурсные планы. DecisionLedger AI: заявлены Monte Carlo, найм и подрядчики.\nZephior / BidderOps: заявлены bid/no-bid и go/no-go. Индивидуальная разработка в Works / 1С / Optimacros — сильная альтернатива.\nНАУКА · Shaik et al., DOI 10.1177/10591478251407559: стохастический выбор B2B возможностей; ближайший научный аналог, не актив СберТеха.',2790,4870,2740,170,18)
    note('innovation','ГИПОТЕЗА C: совместная оптимизация потенциальных контрактов, предварительных резервов и финансирования при зависимых сценариях получения заказов с Commitment Gate.\nМировое отличие не доказано. Вероятности / CVaR / MILP / связь CRM и PM сами по себе не новизна. Shaik et al. и сильные коммерческие аналоги учитываются.\nСравнить общую задачу с настроенными Works / Timetta / 1С / Optimacros: допустимая прибыль, cash shortfall, риск, сроки настройки и TCO. Нет измеренного превосходства.',40,5110,5490,165,19)
    note('quality-economy','ПРОЕКТНЫЕ ЦЕЛИ: ограничения и статус расчёта явны; p95 анализа ≤30 с, оптимизация ≤5 мин либо лимит, gap ≤5% при наличии границы — не измеренные показатели.\nMVP: один сегмент интеграторов, экспертные вероятности, CSV/JSON + один API-адаптер. 26 требований = 18 Must / 7 Should / 1 Could; 6 BR отдельно. Остальные — дерево/CSV.\nДОПУЩЕНИЯ: 6 специалистов, 6 мес. разработки + 2 мес. пилота; бюджет 23,94 млн ₽. Цены Lite / Business / Enterprise и рынок не подтверждены.\nПилот A ручной выбор; B взвешенная CRM; C Works/Timetta/1С; D корректная Optimacros / индивидуальная модель; E BP. Малые demos не доказывают промышленный MVP.',40,5340,5490,205,18)
    pe['refs']=[{'slot':'back','target':'EA-00','rect':[40,5600,5490,85]}]
    cfg['views']=[pe,nav];cfg['navigation_docks']=[]
    save_json(MAT/'build.json',cfg)
    save(MAT/'view-elements.csv',csv_data([{'view_id':p['id'],**r} for p in cfg['views'] for r in p['cards']]))
    save(MAT/'view-relationships.csv',csv_data([{'view_id':p['id'],**r} for p in cfg['views'] for r in p['links']]))
    print('Layout:',len(pe['cards']),'occurrences;',len(pe['links']),'visible relations; exactly one PE view')

if __name__=='__main__':main()
