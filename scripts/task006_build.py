"""Import the analyst inventory and comparison addendum; never write Archi files."""
from collections import Counter, defaultdict
import csv
import io
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from model_common import ROOT, digest, write_json
from task002_build import rows, table
from task004_build import strict_merge

MATERIALS=ROOT/'tasks/TASK-006-materials'
DEST=ROOT/'architecture/products'
ADDENDUM=ROOT/'PRODUCT-COMPARISON-addendum.md'
CSV_KEYS={'products.csv':'product_id','prior-discovery.csv':'candidate_id',
 'prior-crosswalk.csv':'candidate_id','research-queue.csv':'product_id','product-links.csv':'id'}

def canonical(url):return url.rstrip('/')

def parse_addendum(text):
    blocks=[]
    for m in re.finditer(r'^### (PRD-\d{3}) ([^\n]+)\n(.*?)(?=\n### |\n## |\Z)',text,re.M|re.S):
        blocks.append({'product_id':m[1],'name':m[2].strip(),'body':m[3].strip(),
            'urls':list(dict.fromkeys(re.findall(r'https://[^\s;]+',m[3])))})
    if len(blocks)!=12:raise ValueError('Expected twelve supplied comparisons')
    return blocks

def csv_bytes(fields,records):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(records)
    return f.getvalue().encode('utf-8-sig')

def schema_merge(path,incoming_path,key):
    fields,old=rows(path);new_fields,incoming=rows(incoming_path)
    if fields!=new_fields:raise ValueError('Registry schema mismatch '+str(incoming_path))
    merged,conflicts=strict_merge(old,incoming,key)
    if conflicts:raise ValueError('Registry conflict '+str(conflicts))
    return fields,old,merged

def unique(records,key):
    values=[r[key] for r in records]
    if len(values)!=len(set(values)) or not all(values):raise ValueError('Duplicate/empty '+key)

def main():
    data={p.name:rows(p)[1] for p in MATERIALS.glob('*.csv')}
    if len(data)!=8:raise ValueError('Unexpected packet files')
    products=data['products.csv'];unique(products,'product_id');ids={r['product_id'] for r in products}
    if len(ids)!=179:raise ValueError('Expected 179 research records, not a count of commercial products')
    for name,key in CSV_KEYS.items():unique(data[name],key)
    prior_fields,prior=rows(ROOT/'research/product-discovery.csv')
    if rows(MATERIALS/'prior-discovery.csv')[0]!=prior_fields or prior!=data['prior-discovery.csv']:raise ValueError('Prior discovery differs; do not overwrite')
    crosswalk=data['prior-crosswalk.csv']
    if {r['candidate_id'] for r in crosswalk}!={r['candidate_id'] for r in prior} or any(r['product_id'] not in ids for r in crosswalk):raise ValueError('Invalid discovery crosswalk')
    if {r['product_id'] for r in data['research-queue.csv']}!=ids:raise ValueError('Incomplete research queue')
    for r in data['identity-questions.csv']:
        if not {r['left_id'],r['right_id']}<=ids or r['status']!='H':raise ValueError('Invalid identity question')
    for r in data['product-links.csv']:
        if not {r['source_product_id'],r['target_product_id']}<=ids:raise ValueError('Invalid product endpoint')
    if {p.stem for p in (MATERIALS/'passports').glob('*.md')}!=ids:raise ValueError('Passport coverage mismatch')
    for r in products:
        text=(MATERIALS/'passports'/(r['product_id']+'.md')).read_text(encoding='utf-8-sig')
        if not text.startswith('# '+r['product_id']+' — '+r['name']) or len(re.findall(r'^## [1-7]\.',text,re.M))!=7:raise ValueError('Invalid supplied passport')
    sf,old_sources,sources=schema_merge(ROOT/'research/sources.csv',MATERIALS/'sources.csv','source_id')
    cf,old_claims,claims=schema_merge(ROOT/'research/claims.csv',MATERIALS/'claims.csv','claim_id')
    text=ADDENDUM.read_text(encoding='utf-8-sig');blocks=parse_addendum(text)
    by_id={r['product_id']:r for r in products}
    # Allocate only absent addendum URLs; existing S-* are never renumbered/collapsed.
    url_index=defaultdict(list)
    for r in sources:url_index[canonical(r['url'])].append(r['source_id'])
    used={r['source_id'] for r in sources};addendum_sources=[];url_mapping=[];comparison_claims=[]
    for b in blocks:
        if b['product_id'] not in ids or b['name']!=by_id[b['product_id']]['name']:raise ValueError('Comparison identity mismatch')
        source_ids=[]
        for url in b['urls']:
            key=canonical(url)
            if not url_index[key]:
                number=max([int(k[2:]) for k in used if re.fullmatch(r'S-\d+',k)]+[0])+1
                sid=f'S-{number:03}';used.add(sid);url_index[key].append(sid)
                domain=urlsplit(url).netloc
                record=dict.fromkeys(sf,'');record.update(source_id=sid,title='Ссылка сравнительного дополнения: '+url,
                    publisher=domain,url=url,locator='Указана в PRODUCT-COMPARISON-addendum.md; раздел '+b['product_id'],
                    limitations='URL предоставлен аналитиком. Прямое открытие и проверка функций не выполнены в TASK-006; accessed_at намеренно пусто.')
                sources.append(record);addendum_sources.append(record)
            sid=url_index[key][0];source_ids.append(sid)
            url_mapping.append({'product_id':b['product_id'],'url':url,'source_id':sid})
        b['source_ids']=';'.join(dict.fromkeys(source_ids))
        b['claim_id']='CL-006-CMP-'+b['product_id'][-3:]
        comparison_claims.append({'claim_id':b['claim_id'],
            'statement':'Предоставлен предварительный аналитический сравнительный материал для '+b['product_id']+' '+b['name']+'; сценарии и выводы выбора требуют индивидуальной верификации.',
            'status':'I','source_ids':b['source_ids'],'premise_claim_ids':'CL-006-'+b['product_id'][-3:],
            'rationale':'Происхождение: PRODUCT-COMPARISON-addendum.md. Это регистрация аналитического материала, не независимое подтверждение всех технических свойств его сторон.',
            'as_of':'2026-12-09','scope':'Предварительный продуктовый сравнительный анализ',
            'verification_needed':'Да: версии/редакции обеих сторон, функции, лицензии, поставка, ограничения, TCO и PoC; не complete'})
    claims,conflicts=strict_merge(claims,comparison_claims,'claim_id')
    if conflicts:raise ValueError('Comparison claim ID conflict '+str(conflicts))
    unique(sources,'source_id');unique(claims,'claim_id')
    sids={r['source_id'] for r in sources};cids={r['claim_id'] for r in claims}
    for name,records in {**data,'merged-claims':claims}.items():
        for r in records:
            if not set(filter(None,r.get('source_ids','').split(';')))<=sids:raise ValueError('Unknown source in '+name)
            refs=(r.get('claim_ids','')+';'+r.get('premise_claim_ids','')).split(';')
            if not set(filter(None,refs))<=cids:raise ValueError('Unknown claim in '+name)
    # Content receipts protect all model/checkpoint files and previous rendered views.
    before_path=ROOT/'reports/task-006-before.json'
    if not before_path.exists():
        protected=[*list((ROOT/'models').rglob('*.archimate')),*list((ROOT/'exports').rglob('*')),
                   *list((ROOT/'research/discovery').rglob('*.csv')),ROOT/'research/product-discovery.csv',
                   ROOT/'research/cases.csv',ROOT/'research/organization-discovery.csv']
        protected=[p for p in protected if p.is_file()]
        original=Path(json.loads((ROOT/'reports/baseline.json').read_text(encoding='utf-8'))['source'])
        write_json(before_path,{'protected':{str(p.relative_to(ROOT)):digest(p) for p in protected},
            'external_source':str(original),'external_sha256':digest(original),'sources':old_sources,'claims':old_claims})
    before=json.loads(before_path.read_text(encoding='utf-8'))
    for path,sha in before['protected'].items():
        if digest(ROOT/path)!=sha:raise ValueError('Protected file changed: '+path)
    if digest(before['external_source'])!=before['external_sha256']:raise ValueError('External baseline changed')
    output={};add=lambda p,b:output.__setitem__(str(p),b.encode('utf-8') if isinstance(b,str) else b)
    for name in CSV_KEYS.keys()|{'identity-questions.csv'}:
        path=DEST/name
        if path.exists():
            if name=='identity-questions.csv':
                if rows(path)!=rows(MATERIALS/name):raise ValueError('Identity register changed; preserve for review')
            else:
                fields,old=rows(path);incoming_fields,incoming=rows(MATERIALS/name)
                if fields!=incoming_fields:raise ValueError('Catalog schema mismatch')
                merged,conflicts=strict_merge(old,incoming,CSV_KEYS[name])
                if conflicts:raise ValueError('Catalog ID conflict '+str(conflicts))
                if merged!=incoming:raise ValueError('Additional catalog rows exist; review scope before regenerating indexes')
        add(path,(MATERIALS/name).read_bytes())
    for name in ['README.md','TASK-006.md','validation.txt','sources.csv','claims.csv']:
        add(DEST/'provenance/task-006'/name,(MATERIALS/name).read_bytes())
    add(DEST/'comparisons/PRODUCT-COMPARISON-addendum.md',ADDENDUM.read_bytes())
    compare_index={b['product_id']:b for b in blocks};coverage=[];comparison_rows=[];catalog=[]
    discover=defaultdict(list)
    for r in crosswalk:discover[r['product_id']].append(r['candidate_id'])
    for r in products:
        key=r['product_id'];b=compare_index.get(key);source=(MATERIALS/'passports'/(key+'.md')).read_bytes()
        add(DEST/'provenance/task-006/passports'/(key+'.md'),source)
        state='provided_first_pass' if b else 'pending'
        appendix='\n\n## 8. Сравнительный блок — незавершённое исследование\n\n'
        appendix+='Состояние: '+state+'. Исходное состояние паспорта '+r['passport_state']+' сохранено.\n'
        if b:
            appendix+=f'Предоставленный аналитиком материал: [сравнение {key}](../comparisons/{key}.md).\nИсточники: {b["source_ids"]}; утверждение о происхождении анализа: {b["claim_id"]} [I].\n'
            card=f'# Предварительное сравнение {key} — {r["name"]}\n\nСостояние: provided_first_pass. Происхождение: PRODUCT-COMPARISON-addendum.md, 2026-12-09.\nСценарии и выводы выбора — I, если исходным текстом не отмечено иначе.\nФункции перечислены аналитиком; независимое тестирование не проводилось.\nВерсии, лицензии и актуальная поставка требуют проверки. Не complete.\n\n'+b['body']+'\n\n## Прослеживаемость\n\nИсточники: '+b['source_ids']+'; '+b['claim_id']+' [I].\n[Паспорт](../passports/'+key+'.md). [Исходное дополнение](PRODUCT-COMPARISON-addendum.md).\n'
            add(DEST/'comparisons'/(key+'.md'),card)
            comparison_rows.append({'comparison_id':'CMP-006-'+key[-3:],'product_id':key,'state':state,'analysis_status':'I',
                'source_ids':b['source_ids'],'claim_ids':b['claim_id'],'material_path':'comparisons/'+key+'.md',
                'verification':'NOT RUN: индивидуальная проверка свойств обеих сторон; тесты, лицензии и TCO',
                'open_items':'Полнота десяти критериев не установлена; нет полного версионного feature diff, подтверждённой стоимости, миграционного PoC и доказанного превосходства'})
        else:appendix+='Сравнение с прямым конкурентом, upstream при наличии, альтернативным способом и смежными продуктами: U — отдельный материал ещё не предоставлен.\n'
        appendix+='\nДля дальнейшей доработки обязательны [десять критериев](../COMPARISON-REQUIREMENTS.md).\nНепроверенные версии/функции/лицензии, цены, TCO, сложность миграции и lock-in — U.\nОтсутствие публичного описания не доказывает функциональный пробел.\nНаличие этого раздела не повышает паспорт до complete. Следующий исследовательский проход требует отдельного задания.\n'
        add(DEST/'passports'/(key+'.md'),source+appendix.encode('utf-8'))
        coverage.append({'product_id':key,'passport_state':r['passport_state'],'comparison_state':state,
            'comparison_complete':'false','requirements':'COMPARISON-REQUIREMENTS.md','next_action':'Отдельно верифицировать и заполнить десять критериев; не запускать TASK-007 автоматически'})
        catalog.append({**r,'discovery_ids':discover[key],'claim_ids':['CL-006-'+key[-3:]],'comparison_state':state,
                        'passport_path':'passports/'+key+'.md','comparison_path':'comparisons/'+key+'.md' if b else None})
    add(DEST/'comparison-register.csv',csv_bytes(list(comparison_rows[0]),comparison_rows))
    add(DEST/'comparison-coverage.csv',csv_bytes(list(coverage[0]),coverage))
    add(DEST/'comparisons/source-mapping.csv',csv_bytes(list(url_mapping[0]),url_mapping))
    add(DEST/'catalog.json',json.dumps({'as_of':'2026-12-09','state':'inventory_first_pass','independent_product_count':None,
        'record_count':len(products),'products':catalog},ensure_ascii=False,indent=2)+'\n')
    requirements=ADDENDUM.read_text(encoding='utf-8-sig').split('## Обязательный сравнительный блок паспорта',1)[1].split('## Пример сравнительных карточек',1)[0].strip()
    add(DEST/'COMPARISON-REQUIREMENTS.md','# Требования к сравнительному блоку\n\nИсточник: PRODUCT-COMPARISON-addendum.md. Для всех 179 записей; заполнение требует отдельной верификации.\n\n'+requirements+'\n')
    category=Counter(r['category'] for r in products);kinds=Counter(r['kind'] for r in products)
    index='# Единый продуктовый каталог СберТеха\n\nСрез: 2026-12-09. **179 исследовательских записей; число самостоятельных коммерческих продуктов не установлено.**\n13 расширенных паспортов первого прохода, 166 стартовых; 12 предоставленных сравнений, ни одного complete.\nПервое университетское задание принято выполненным; приоритет — продукты для второго и новые концепции для третьего задания.\nArchiMate не изменяется. TASK-007 не начат.\n\n'
    index+='[Каталог CSV](products.csv) · [JSON](catalog.json) · [Очередь](research-queue.csv) · [Вопросы тождества H](identity-questions.csv) · [DISC-crosswalk](prior-crosswalk.csv) · [Сравнения](comparison-register.csv) · [Покрытие критериев](comparison-coverage.csv)\n\n'
    index+='Общие [источники](../../research/sources.csv) и [утверждения](../../research/claims.csv); [собственная проверка](../../research/task-006-source-verification.csv).\nИсходные паспорта и CSV неизменными сохранены в provenance/task-006/. Дополнение и его 12 карточек — comparisons/.\nF каталога означает зарегистрированное упоминание, не доказанную поставку, полноту функций и рыночное превосходство. Правообладание отдельно от разработки/продажи.\n\n'
    index+=table(['Категория','Записей'],sorted(category.items()))+'\n\n'
    index+=table(['ID','Название','Тип записи','Паспорт','Сравнение','Прежние находки'],[[r['product_id'],r['name'],r['kind'],f'[{r["passport_state"]}](passports/{r["product_id"]}.md)',f'[{"первый проход"}](comparisons/{r["product_id"]}.md)' if r['product_id'] in compare_index else 'U — pending','; '.join(discover[r['product_id']]) or '—'] for r in products])+'\n'
    add(DEST/'README.md',index)
    # Protect user changes to generated files on a rerun, not only semantic ID conflicts.
    result_path=ROOT/'reports/task-006-result.json';last=json.loads(result_path.read_text(encoding='utf-8')) if result_path.exists() else {}
    for path,content in output.items():
        p=Path(path)
        if p.exists() and p.read_bytes()!=content:
            previous=last.get('output_sha256',{}).get(str(p.relative_to(ROOT)))
            if not previous or digest(p)!=previous:raise ValueError('Generated file modified externally: '+str(p))
    outputs_before={str(Path(p).relative_to(ROOT)):digest(p) for p in output if Path(p).exists()}
    sources_before=digest(ROOT/'research/sources.csv');claims_before=digest(ROOT/'research/claims.csv')
    for path,content in output.items():
        p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists() or p.read_bytes()!=content:p.write_bytes(content)
    (ROOT/'research/sources.csv').write_bytes(csv_bytes(sf,sources));(ROOT/'research/claims.csv').write_bytes(csv_bytes(cf,claims))
    output_hashes={str(Path(p).relative_to(ROOT)):digest(p) for p in output}
    verified={'S-084':('OPENED','Индекс документации; отдельные руководства и лицензии не проверены'),
              'S-085':('OPENED','Индекс портфелей; число продуктов и характеристики требуют отдельной проверки'),
              'S-095':('OPENED','Портфель Работа с данными; рекламные показатели не перенесены на отдельные продукты'),
              'S-089':('OPENED','Перечень открытых проектов; лицензии конкретных версий не проверены')}
    audit=[]
    relevant={r['source_id'] for r in data['sources.csv']}|{r['source_id'] for r in url_mapping}
    for s in sources:
        if s['source_id'] not in relevant:continue
        check,limitation=verified.get(s['source_id'],('NOT RUN','Сохранены предоставленные аналитиком URL/ограничения. Индивидуальная проверка страницы и всех функций в TASK-006 не выполнялась.'))
        audit.append({'source_id':s['source_id'],'url':s['url'],'analyst_date':s['accessed_at'],
                      'codex_check':check,'codex_date':'2026-12-09' if check=='OPENED' else '', 'limitations':limitation})
    audit_path=ROOT/'research/task-006-source-verification.csv'
    if not audit_path.exists():audit_path.write_bytes(csv_bytes(list(audit[0]),audit))
    elif rows(audit_path)[1]!=audit:raise ValueError('Source access audit differs; retain observations for review')
    for path,value in before['protected'].items():
        if digest(ROOT/path)!=value:raise ValueError('Protected file changed during build')
    result={'status':'PASS','phase':'inventory_first_pass','records':len(products),'category_counts':dict(category),'kind_counts':dict(kinds),
        'passport_states':dict(Counter(r['passport_state'] for r in products)), 'comparisons':len(blocks),'comparison_complete':0,
        'prior_discovery_preserved':len(prior),'crosswalk':len(crosswalk),'identity_questions':len(data['identity-questions.csv']),
        'product_links':len(data['product-links.csv']),'registry_counts':{'sources':len(sources),'claims':len(claims)},
        'new_packet_sources':len(data['sources.csv']),'new_packet_claims':len(data['claims.csv']),
        'new_addendum_sources_total':sum('Ссылка сравнительного дополнения:' in r['title'] for r in sources),
        'comparison_claims':len(comparison_claims),'source_mapping':url_mapping,'conflicts':[],
        'protected_files':len(before['protected']),'working_model_sha256':digest(ROOT/'models/sbertech.archimate'),
        'output_sha256':output_hashes,'material_sha256':{str(p.relative_to(MATERIALS)):digest(p) for p in MATERIALS.rglob('*') if p.is_file()},
        'addendum_sha256':digest(ADDENDUM),'idempotent':outputs_before==output_hashes and sources_before==digest(ROOT/'research/sources.csv') and claims_before==digest(ROOT/'research/claims.csv')}
    write_json(result_path,result)
    print(json.dumps({k:result[k] for k in ['status','records','passport_states','comparisons','registry_counts','identity_questions','idempotent']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
