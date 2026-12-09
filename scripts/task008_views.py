"""Readable overview pages and separate, explicit relationship details."""
from collections import defaultdict
from task007_common import *
from task008_spec import MAT,OUT

def plans(cfg,rejected):
    result=[];rels={r['id']:r for r in cfg['relationships'] if r['id'] not in rejected}
    labels=cfg['labels'];covered=set()
    def base(id,title,warning=''):
        return {'id':id,'title':title,'width':1540,'footer':1000,'cards':[],'links':[],'notes':[],
            'warning':warning or 'I — доказательная архитектурная интерпретация; не подтверждение текущего внутреннего использования. Права, предложение, распространение, использование, тип, семейство и жизненный цикл — разные признаки.'}
    def card(p,key,x,y,slot=None,w=440,h=145):
        slot=slot or key;p['cards'].append({'key':key,'slot':slot,'rect':[x,y,w,h]});return slot
    def link(p,r,s,t):
        p['links'].append({'id':r['id'],'source_slot':s,'target_slot':t});covered.add(r['id'])
    def grid(id,title,keys,warning=''):
        chunks=[keys[i:i+12] for i in range(0,len(keys),12)]
        for n,chunk in enumerate(chunks):
            p=base(id+(chr(97+n) if len(chunks)>1 else ''),title+(f' — лист {n+1}/{len(chunks)}' if len(chunks)>1 else ''),warning)
            for i,key in enumerate(chunk):card(p,key,35+(i%3)*510,200+(i//3)*200,w=460,h=155)
            p['footer']=220+((len(chunk)+2)//3)*200;result.append(p)
    grid('EA-05.0','Карта направлений продуктового портфеля',['ENT-001','GRP8-PORTFOLIO']+list(cfg['theme_keys'].values()))
    grid('EA-05.1','Семейства, рыночные и технические аспекты',[k for k in cfg['labels'] if k in {
        'PA-PRD-002','PA-PRD-029','PA-PRD-053','PA-PRD-088','PA-PRD-155','OFFER8-PRD-001','OFFER8-PRD-010','OFFER8-PRD-089','PA-PRD-114'}],
        'Product — аспект предложения; Grouping — семейство; ApplicationComponent/SystemSoftware — реализация. Один PRD может иметь несколько аспектов. Число записей не равно числу коммерческих продуктов.')
    for theme,keys in cfg['themes'].items():
        grid(theme,cfg['theme_titles'][theme],keys,
            'Датированный кейс 2024. Внутреннее использование известно только в контексте публикации; состояние на 09.12.2026 U. Не карта текущих установок.'
            if theme in {'EA-05.12','EA-05.18'} else '')
    # Each row has its own endpoint occurrences; no crossing edges through other cards.
    def pairs(id,title,items,warning=''):
        for n,start in enumerate(range(0,len(items),5)):
            chunk=items[start:start+5];p=base(id+(chr(97+n) if len(items)>5 else ''),title,warning)
            p['width']=1540
            for i,r in enumerate(chunk):
                y=210+i*230;s=card(p,r['source_id'],35,y,r['id']+':s',w=480,h=155)
                t=card(p,r['target_id'],1040,y,r['id']+':t',w=480,h=155)
                link(p,r,s,t)
            p['footer']=240+len(chunk)*230;result.append(p)
    # Grouping relations are analytical classifications, not claims of legal ownership.
    pairs('EA-05.0-detail','Граница каталога и аналитические направления',
        [r for r in rels.values() if r['id']=='R8-SCOPE' or r['id'].startswith('R8-GROUP-')])
    groups=defaultdict(list)
    for r in rels.values():
        if r['research_link_id'] and r['type']=='AggregationRelationship':groups[r['source_id']].append(r)
    for n,(source,items) in enumerate(sorted(groups.items())):
        pid=source.replace('PA-','');family='EA-05.14-'+pid
        pairs(family,'Состав: '+labels[source]['name'],items,
            'Aggregation — документированный состав указанной версии, не эксклюзивное владение и не обязательность каждой опции. Повторные карточки с одним ID — один объект. Даты/редакции — свойства связей.')
    # Explicit service chains show actual responsibility and realization, never merely a classification line.
    chains=[1,30,42,89,114]
    for j,start in enumerate(range(0,len(chains),3)):
        p=base('EA-05.13'+chr(97+j),'Сервисы и функции: реализация предоставляемого поведения')
        for i,n in enumerate(chains[start:start+3]):
            pid=f'PRD-{n:03}';y=210+i*300
            keys=[cfg['prd_map'][pid],'FN8-'+pid,'SVC8-'+pid]
            slots=[card(p,k,35+kidx*520,y,w=430,h=185) for kidx,k in enumerate(keys)]
            for suffix,a,b in [('ASSIGN',0,1),('SVC',1,2)]:link(p,rels['R8-'+suffix+'-'+pid],slots[a],slots[b])
        p['footer']=260+min(3,len(chains)-start)*300;result.append(p)
    pairs('EA-05.15','Бизнес-возможности: основания в существующих функциях',
        [r for r in rels.values() if r['id'].startswith('R8-CAP-')],
        'Capability — способность, I из существующей бизнес-функции. Зрелость и эффективность не оценены; установка продуктового ПО внутри предприятия не выводится.')
    pairs('EA-05.16','Категории потребителей: интерес к GitVerse',[rels['R8-GITVERSE-INTEREST']],
        'Stakeholder — категория заинтересованности, не контрактный потребитель. Поставка конкретному заказчику и внедрение не подразумеваются.')
    integration=[r for r in rels.values() if r['research_link_id'] and r['type']=='AssociationRelationship']
    if integration:pairs('EA-05.17','Документированные межпродуктовые интеграции',integration,
        'Association означает документированное структурное взаимодействие. Направление Flow, обязательность и фактическая инсталляция не выведены из совместимости.')
    pairs('EA-05.19','Сквозные аспекты: предложение, сервис, предприятие',
        [r for r in rels.values() if r['id'].startswith('R8-OFFER-') or r['id']=='R8-GITVERSE-BS'])
    remaining=[r for r in rels.values() if r['id'] not in covered]
    if remaining:pairs('EA-05.14-upstream','Технологическая основа и опубликованный состав',remaining)
    if set(rels)!=covered:raise ValueError('Unrepresented formal relationships')
    shown={c['key'] for p in result for c in p['cards']}
    missing={e['id'] for e in cfg['elements']}-shown
    if missing:grid('EA-05.1-detail','Дополнительные архитектурные аспекты',sorted(missing))
    return result

def main():
    cfg=load_json(MAT/'specification.json');pre=load_json(OUT/'metamodel-preflight.json')
    rejected={r['id'] for r in pre['rejected']};views=plans(cfg,rejected)
    save_json(MAT/'view-plans.json',views)
    save(MAT/'view-elements.csv',csv_data([{'view_id':v['id'],'element_id':key} for v in views for key in sorted({c['key'] for c in v['cards']})]))
    save(MAT/'view-relationships.csv',csv_data([{'view_id':v['id'],'relationship_id':l['id']} for v in views for l in v['links']]))
    save(MAT/'views.md','# Представления TASK-008\n\n'+
        'Обзоры и детали разнесены; детали используют повторные вхождения общих элементов.\n\n'+
        '| Вид | Назначение | Вхождений | Связей |\n|---|---|---:|---:|\n'+''.join(
        f"| {v['id']} | {v['title']} | {len(v['cards'])} | {len(v['links'])} |\n" for v in views))
    print('View plans:',len(views),'rejected relationships excluded:',len(rejected))

if __name__=='__main__':main()
