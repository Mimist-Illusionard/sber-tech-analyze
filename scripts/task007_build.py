"""Consolidate ten research packages, retaining the complete pre-import state."""
from collections import Counter, defaultdict
from urllib.parse import urlsplit
from task007_common import *

def reference_errors(tables, products, sources, claims):
    errors=[]
    for table,data in tables.items():
        for n,row in enumerate(data,2):
            for key,allowed in [('source_ids',sources),('source_id',sources),('claim_ids',claims),
                ('claim_id',claims),('premise_claim_ids',claims),('product_id',products),
                ('product_ids',products),('source_product_id',products),('target_product_id',products),('parent_id',products)]:
                if key not in row:continue
                for value in tokens(row[key])-allowed:
                    errors.append({'table':table,'row':n,'field':key,'unresolved':value})
            # The legacy parent column can also contain a descriptive label.
            for value in re.findall(r'PRD-\d{3}',row.get('parent','')):
                if value not in products:errors.append({'table':table,'row':n,'field':'parent','unresolved':value})
    return errors

def main():
    before=load_json(REPORTS/'before.json');audit=load_json(REPORTS/'audit.json')
    decision=load_json(ROOT/'research/task-007-resolution.json')
    if decision['decision']!='preserve_local_ids_reassign_incoming_url_collisions':raise ValueError('Unapproved source conflict resolution')
    for name,digest in {**before['protected'],**audit['material_sha256'],**audit['specification_sha256']}.items():
        if sha(ROOT/name)!=digest:raise ValueError('Protected/input file changed '+name)
    if sha(before['external_source'])!=before['external_sha256']:raise ValueError('External baseline changed')
    tables,markdown,package_counts=collect()
    mapping={r['incoming_source_id']:r['canonical_source_id'] for r in audit['source_id_collisions']}
    fields_s=list(before['old_sources'][0]); fields_c=list(before['old_claims'][0])
    sources=[dict(x) for x in before['old_sources']]; claims=[dict(x) for x in before['old_claims']]
    si={r['source_id']:r for r in sources};ci={r['claim_id']:r for r in claims}
    observations=[];stage_results=[];source_seen={};claim_history=[]
    for stage in PACKETS:
        new_s=new_c=0
        for original in tables['sources.csv']:
            if not original['origin_file'].startswith('tasks/'+stage+'/'):continue
            row=scoped_map(original,mapping);sid=row['source_id']
            observations.append({**original,'canonical_source_id':sid,
                'url_group':canonical(original['url']),'verification_author':'provided_analyst',
                'independent_evidence':'false'})
            source_seen[original['source_id']]=sid
            if sid in si:
                if canonical(si[sid]['url'])!=canonical(row['url']):raise ValueError('Unresolved source URL collision '+sid)
            else:
                record={k:row.get(k,'') for k in fields_s};sources.append(record);si[sid]=record;new_s+=1
        for original in tables['claims.csv']:
            if not original['origin_file'].startswith('tasks/'+stage+'/'):continue
            row=scoped_map(original,mapping);record={k:row.get(k,'') for k in fields_c};cid=record['claim_id']
            if cid in ci and ci[cid]!=record:raise ValueError('Claim collision '+cid)
            if cid not in ci:claims.append(record);ci[cid]=record;new_c+=1
            claim_history.append({**original,'canonical_source_ids':record['source_ids']})
        # Check each stage after all its source/claim additions. References to old prerequisites resolve here.
        errors=reference_errors({'claims':claims},set(),set(si),set(ci))
        if errors:raise ValueError('Stage references '+str(errors[:5]))
        stage_results.append({'stage':stage,'new_sources':new_s,'new_claims':new_c,
            'sources_after_stage':len(sources),'claims_after_stage':len(claims),'check':'PASS'})
    # Own web observations are never substituted for analyst checks or an inaccessible license.
    web=load_json(ROOT/'research/task-007-web-observations.json');web_rows=[];own_claims=[]
    next_source=max(int(x[2:]) for x in si)+1
    by_url=defaultdict(list)
    for row in sources:by_url[canonical(row['url'])].append(row['source_id'])
    for n,item in enumerate(web['observations'],1):
        url=item['url'];sids=by_url.get(canonical(url),[])
        if not sids:
            sid=f'S-{next_source:03}';next_source+=1
            record=dict.fromkeys(fields_s,'');record.update(source_id=sid,title='TASK-007: '+url,
                publisher=urlsplit(url).netloc,url=url,accessed_at=web['date'] if item['state']=='OPENED' else '',
                locator=item['locator'],limitations='Собственная выборочная проверка: '+item['finding'])
            sources.append(record);si[sid]=record;by_url[canonical(url)].append(sid);sids=[sid]
        sid=sids[0];cid=f'T7V-{n:03}'
        web_rows.append({'observation_id':f'WEB7-{n:03}','source_id':sid,'url':url,'checked_at':web['date'],
            'state':item['state'],'locator':item['locator'],'finding':item['finding'],
            'product_ids':item['product_ids'],'author':'Codex','claim_id':cid})
        record=dict.fromkeys(fields_c,'');record.update(claim_id=cid,statement=item['finding'],
            status='F' if item['state']=='OPENED' else 'U',source_ids=sid,rationale='Собственная проверка: '+item['locator'],
            as_of=web['date'],scope='TASK-007; '+item['product_ids'],
            verification_needed='Ограничено указанной страницей/версией; не испытание продукта и не юридическое заключение.')
        claims.append(record);ci[cid]=record;own_claims.append(record)
    # Use primary rows, not their derived index, to populate the single existing catalog.
    products=records(SNAP/'architecture/products/products.csv');product_by_id={r['product_id']:r for r in products}
    original_rows=[]
    for original in tables['new-products.csv']:
        row=scoped_map(original,mapping);pid=row['product_id']
        if pid in product_by_id:raise ValueError('New product ID already registered '+pid)
        product_by_id[pid]=row;products.append(row);original_rows.append(original)
    products.sort(key=lambda r:r['product_id']);unique(products,'product_id')
    for row in products:
        row['catalog_action']='registry_only_pending_identity_check' if int(row['product_id'][4:])>=180 else 'retained_from_task006'
        row['research_state']='partial'
    pids=set(product_by_id)
    if pids!={f'PRD-{i:03}' for i in range(1,431)}:raise ValueError('Expected exactly PRD-001–430')
    source_crosswalk=[]
    for sid,target in sorted(source_seen.items()):
        original=next(r for r in tables['sources.csv'] if r['source_id']==sid)
        source_crosswalk.append({'original_source_id':sid,'canonical_source_id':target,'url':original['url'],
            'resolution':'approved_collision_reassignment' if sid!=target else 'preserved',
            'namespace':'TASK-007 input','decision_file':'research/task-007-resolution.json' if sid!=target else ''})
    normal={name:[{**scoped_map(row,mapping),'original_source_ids':row.get('source_ids','')}
        for row in data] for name,data in tables.items() if name not in {'claims.csv','sources.csv','new-products.csv'}}
    old_links=records(SNAP/'architecture/products/product-links.csv')
    links=[{**r,'link_id':r['id'],'relation_kind':r['relation'],'note':r['qualifier'],
        'origin_file':'tasks/TASK-006-materials/product-links.csv','origin_row':str(n)} for n,r in enumerate(old_links,2)]
    links+=normal['product-links.csv']
    # F is restricted to naming in the exact opened vendor document; no semantic record merge.
    for n,(left,right,cid,note) in enumerate([
        ('PRD-074','PRD-180','T7V-006','DPM 2.18.0: прямое альтернативное название; все версии/поставки не отождествлены.'),
        ('PRD-018','PRD-019','T7V-014','Страница Ocean DB 1.2.0 прямо ссылается на О.К.Е.А.Н.; юридическая и бинарная идентичность отдельно.')],1):
        links.append({'link_id':f'T7V-LINK-{n:03}','source_product_id':left,'target_product_id':right,
            'relation_kind':'documented_name_correspondence','status':'F','source_ids':ci[cid]['source_ids'],
            'claim_ids':cid,'note':note,'origin_file':'research/task-007-web-observations.json','origin_row':cid})
    unique(links,'link_id')
    questions=[]
    for n,r in enumerate(records(SNAP/'architecture/products/identity-questions.csv'),2):
        questions.append({**r,'question_id':f'T6-IQ-{n-1:03}','product_ids':r['left_id']+';'+r['right_id'],
            'question':r['left_name']+' / '+r['right_name'],'action':r['next_action'],
            'origin_file':'tasks/TASK-006-materials/identity-questions.csv','origin_row':str(n),'resolution_state':'open'})
    for r in normal['identity-questions.csv']:
        questions.append({**r,'status':'U','resolution_state':'open'})
    # Preserve Markdown normalization guidance as actionable questions, without promoting its assertions.
    md_questions=[]
    for origin,text in markdown.items():
        if origin.endswith('identity-questions.md'):
            for n,line in enumerate(text.splitlines(),1):
                if line.startswith('- '):
                    md_questions.append({'question_id':f'T7-MDQ-{len(md_questions)+1:03}',
                        'product_ids':';'.join(dict.fromkeys(re.findall(r'PRD-\d{3}',line))),
                        'question':line[2:],'status':'U','action':'Сверить точные версии/поставки; сохранить ID; не объединять автоматически.',
                        'origin_file':origin,'origin_row':str(n),'resolution_state':'open'})
    questions+=md_questions
    # Two questions now have scoped documentary observations, but still retain unresolved scope.
    for row in questions:
        ids=tokens(row['product_ids'])
        if {'PRD-074','PRD-180'}<=ids:row.update(resolution_state='documented_name_scope_only',verification_claim_id='T7V-006')
        if {'PRD-018','PRD-019'}<=ids:row.update(resolution_state='documented_name_scope_only',verification_claim_id='T7V-014')
    unique(questions,'question_id')
    # Exact-name overlap is a review candidate, never an automatic merge.
    names=defaultdict(list)
    for row in products:names[re.sub(r'[^\w]+','',row['name'].casefold())].append(row['product_id'])
    name_overlaps=[{'review_id':f'T7-NAME-{n:03}','product_ids':';'.join(ids),'status':'H',
        'action':'Проверить код, редакцию, владельца и область; имя само по себе не доказывает тождество.'}
        for n,ids in enumerate((v for v in names.values() if len(v)>1),1)]
    validation={'products':products,'claims':claims,'sources':sources,'links':links,'questions':questions}
    validation.update({name:data for name,data in normal.items() if name not in {'comparison-register.csv','product-links.csv','identity-questions.csv'}})
    errors=reference_errors(validation,pids,set(si),set(ci))
    unique(sources,'source_id');unique(claims,'claim_id')
    if any(r['status'] not in STATUSES for r in claims+links):raise ValueError('Invalid evidence status')
    registry=normal['registry-crosswalk.csv'];unique(registry,'registry_number')
    if len(registry)!=94:raise ValueError('Registry coverage differs')
    if errors:
        save(REPORTS/'unresolved-references.csv',csv_data(errors,['table','row','field','unresolved']))
        raise ValueError('Unresolved references: '+str(errors[:10]))
    # Prepare the complete candidate in memory before publishing any catalog/registry file.
    output={};emit=lambda path,raw:output.__setitem__(relative(path),raw if isinstance(raw,bytes) else raw.encode('utf-8'))
    emit_csv=lambda path,data,fields=None:emit(path,csv_data(data,fields))
    emit_csv(ROOT/'research/sources.csv',sources,fields_s);emit_csv(ROOT/'research/claims.csv',claims,fields_c)
    emit_csv(DEST/'products.csv',products)
    emit_csv(DEST/'source-crosswalk.csv',source_crosswalk)
    prior_crosswalk=records(SNAP/'architecture/products/prior-crosswalk.csv')
    emit_csv(DEST/'product-crosswalk.csv',[{'original_product_id':r['product_id'],'retained_product_id':r['product_id'],
        'record_action':'registry_only_pending_identity_check' if int(r['product_id'][4:])>=180 else 'preserved',
        'prior_discovery_ids':';'.join(x['candidate_id'] for x in prior_crosswalk if x['product_id']==r['product_id']),
        'origin_file':r.get('origin_file','tasks/TASK-006-materials/products.csv'),
        'semantic_merge':'none'} for r in products])
    aliases=[{'product_id':r['product_id'],'provided_aliases':r.get('aliases',''),'name':r['name'],
        'status':'as_supplied','source_ids':r.get('source_ids',''),'resolution':'retain_record_no_auto_merge'}
        for r in products if r.get('aliases')]
    aliases += [{'product_id':left,'provided_aliases':product_by_id[right]['name'],'name':product_by_id[left]['name'],
        'related_product_id':right,'status':'F_documented_name_scope_only','source_ids':ci[cid]['source_ids'],
        'claim_ids':cid,'resolution':'retain_both_ids_verify_version_and_distribution'}
        for left,right,cid in [('PRD-074','PRD-180','T7V-006'),('PRD-018','PRD-019','T7V-014')]]
    emit_csv(DEST/'aliases.csv',aliases)
    emit_csv(DEST/'product-links.csv',links);emit_csv(DEST/'identity-questions.csv',questions)
    emit_csv(DEST/'overlap-questions.csv',normal['overlap-questions.csv'])
    emit_csv(DEST/'name-overlaps.csv',name_overlaps,['review_id','product_ids','status','action'])
    emit_csv(ROOT/'research/task-007/source-observations.csv',observations)
    emit_csv(ROOT/'research/task-007/claim-history.csv',claim_history)
    emit_csv(ROOT/'research/task-007/source-verification.csv',web_rows)
    for name,data in normal.items():
        if name not in {'product-links.csv','identity-questions.csv','overlap-questions.csv','research-queue.csv','comparison-register.csv','comparison-updates.csv'}:
            emit_csv(DEST/name,data)
    for name,data in tables.items():emit_csv(DEST/'history'/name,data)
    emit_csv(DEST/'comparison-register.csv',normal['comparison-register.csv'])
    emit_csv(DEST/'comparison-updates.csv',normal['comparison-updates.csv'])
    cards=defaultdict(list)
    for package in PACKETS:
        for path in sorted((ROOT/'tasks'/package/'comparisons').glob('*.md')):
            pid=path.stem
            if pid not in pids:raise ValueError('Unknown passport ID '+str(path))
            cards[pid].append(path)
            emit(DEST/'provenance/task-007'/package/'comparisons'/path.name,path.read_bytes())
    if set(cards)!=pids or sum(map(len,cards.values()))!=601:raise ValueError('601 cards / 430 IDs required')
    coverage=[];queue=[];catalog=[]
    updates=defaultdict(list)
    for row in normal['comparison-updates.csv']:updates[row['product_id']].append(row)
    for row in products:
        pid=row['product_id'];kind=classification(row['kind']);is_new=int(pid[4:])>=180
        indexrow={'product_id':pid,'name':row['name'],'kind_original':row['kind'],'classification_I':kind,
            'catalog_action':'registry_only_pending_identity_check' if is_new else 'retained_from_task006',
            'comparison_versions':str(len(cards[pid])),'research_state':'partial','comparison_complete':'false',
            'source_ids':row.get('source_ids',''),'passport_path':'passports/'+pid+'.md'}
        coverage.append(indexrow)
        qs=[q['question_id'] for q in questions if pid in tokens(q['product_ids'])]
        open_q=[u['open_question'] for u in updates[pid] if u.get('open_question')]
        initial_q=[q.get('next_action','') for q in normal['research-queue.csv'] if q['product_id']==pid]
        queue.append({'product_id':pid,'name':row['name'],'priority':'1' if kind in {'product_or_offer_candidate','family','edition_or_client','service'} else '3' if kind in {'historical','internal_or_customer_system','legal_record'} else '2',
            'state':'partial','identity_question_ids':';'.join(qs),'open_questions':' | '.join(dict.fromkeys(open_q+initial_q)),
            'next_action':'Проверить первичные документы и точные редакции, происхождение/права, аналоги и условия поставки; U не означает отсутствие функции.',
            'independent_test_state':'NOT RUN','pricing_tco_state':'U'})
        base=SNAP/'architecture/products/passports'/(pid+'.md')
        if base.exists():raw=base.read_bytes()
        else:raw=('# '+pid+' — '+row['name']+'\n\nИсследовательская запись; registry_only_pending_identity_check.\n'
            +'Исходный вид: '+row['kind']+'. Не отдельный коммерческий продукт по одному имени.\n\n'
            +'Описание из первичного реестра: '+row.get('description','')+'\n\n').encode('utf-8')
        additions=['\n\n## TASK-007 — накопленные версии и проверка\n\n'
            'Состояние исследования: **partial**, complete=false. Все прежние разделы сохранены.\n'
            'F — свидетельство в указанном документе, I — вывод, H — гипотеза, U — неизвестно, '
            'P — критерий проверки существующей системы. Это не требования к будущему продукту.\n\n'
            '[Таблица идентичностей](../identity-questions.csv) · [Crosswalk источников](../source-crosswalk.csv).\n'
            'Классификация I: '+kind+'; исходный вид не изменён.\n']
        for path in cards[pid]:
            text=path.read_text(encoding='utf-8-sig')
            # Render canonical references; byte-exact originals are linked and retained separately.
            text=re.sub(r'(?<![\w-])S-\d+\b',lambda m:mapping.get(m[0],m[0]),text)
            additions.append('\n### '+path.parent.parent.name+'\n\n'
                +'[Исходная версия](../provenance/task-007/'+path.parent.parent.name+'/comparisons/'+pid+'.md). '
                +'В этом блоке S-ID приведены по согласованному crosswalk; оригинал сохранён побайтно.\n\n'+text+'\n')
        own=[w for w in web_rows if pid in tokens(w['product_ids'])]
        if own:
            additions.append('\n### Собственная выборочная проверка 2026-12-09\n')
            for w in own:additions.append('\n- '+w['claim_id']+' / '+w['source_id']+' — '+w['state']+': '+w['finding']+' ['+w['locator']+']('+w['url']+').\n')
        additions.append('\n### Оставшаяся проверка\n\n'+(' | '.join(open_q) or 'Индивидуальная проверка версии, состава, прав, доступности и сопоставимых альтернатив остаётся в очереди.')
            +'\n\nЦены, SLA и количественный эффект не переносятся между редакциями. '
            'Закрытые сведения и отсутствие публичного описания не являются доказанным недостатком.\n')
        emit(DEST/'passports'/(pid+'.md'),raw+''.join(additions).encode('utf-8'))
        catalog.append({**row,**indexrow,'comparison_history':[relative(p) for p in cards[pid]],
            'identity_question_ids':qs,'own_verification_claim_ids':[x['claim_id'] for x in own]})
    emit_csv(DEST/'comparison-coverage.csv',coverage);emit_csv(DEST/'research-queue.csv',queue)
    emit(DEST/'catalog.json',json_data({'as_of':'2026-12-09','state':'partial','record_count':430,
        'independent_product_count':None,'products':catalog}))
    readme=['# Продуктовый ландшафт СберТеха — TASK-007\n\n'
        'AS-IS: 2026-12-09. **430 исследовательских записей, не 430 коммерческих продуктов.** '
        'Состояние исследования: **partial**, complete-паспортов: 0.\n\n'
        'Первый проход TASK-006 сохранён; все десять пакетов TASK-007 учтены по порядку. '
        '179 паспортов дополнены, 251 новая запись остаётся registry_only_pending_identity_check. '
        'Все 601 исходная сравнительная карточка сохранены побайтно в provenance/task-007/.\n\n'
        '- [Каталог CSV](products.csv) и [JSON](catalog.json).\n'
        '- [Покрытие и классификация I](comparison-coverage.csv), [очередь](research-queue.csv).\n'
        '- [Идентичности](identity-questions.csv), [пересечения](overlap-questions.csv), [совпадения имён H](name-overlaps.csv).\n'
        '- [Связи](product-links.csv): исследовательские, не ArchiMate.\n'
        '- [Crosswalk источников](source-crosswalk.csv), [группы URL](source-url-groups.csv).\n'
        '- [Лицензии](licenses.csv), [права и дистрибуция](rights-and-distribution.csv), [реестр 94 записей](registry-crosswalk.csv).\n'
        '- [Исходные строки всех CSV](history/), [собственные проверки](../../research/task-007/source-verification.csv).\n'
        '- [Подробный отчёт](../../TASK-007-report.md).\n\n'
        'Разработчик, продавец и правообладатель различаются. F в предоставленном материале может '
        'означать содержание вендорского сообщения/фрагмента, а не независимый тест. '
        'P здесь — критерий проверки существующей системы. Неизвестные функции, цены, SLA и TCO '
        'не заменяются нулём или утверждением об отсутствии. Архитектурная модель не изменена; '
        'Gap Analysis, проектирование и TASK-008 не выполняются.\n\n'
        'Для новых блоков S-ID нормализованы по согласованному crosswalk. Исходные карточки '
        'содержат оригинальные S-ID из пространства имён TASK-007; не разрешайте их через старый '
        'sources.csv без crosswalk. 22 коллизии разрешены по явному решению пользователя.\n\n'
        '## Указатель паспортов\n\n| ID | Название | Исходный вид | Группа I | Версии карточек |\n|---|---|---|---|---:|\n']
    for row in coverage:
        clean=lambda v:str(v).replace('|','\\|').replace('\n',' ')
        readme.append('| ['+row['product_id']+']('+row['passport_path']+') | '+clean(row['name'])+' | '
            +clean(row['kind_original'])+' | '+row['classification_I']+' | '+row['comparison_versions']+' |\n')
    emit(DEST/'README.md',''.join(readme))
    emit_csv(REPORTS/'unresolved-references.csv',[],['table','row','field','unresolved'])
    groups=defaultdict(list)
    for row in sources:groups[canonical(row['url'])].append(row['source_id'])
    emit_csv(DEST/'source-url-groups.csv',[{'url':url,'source_ids':';'.join(ids),'independent_evidence_count':'not_established'}
        for url,ids in sorted(groups.items())])
    # Persist a reviewable candidate on disk, then validate its receipts before promotion.
    candidate=ROOT/'.runtime/task-007-candidate'
    for name,raw in output.items():save(candidate/name,raw)
    old_result=load_json(REPORTS/'result.json') if (REPORTS/'result.json').exists() else None
    for name,raw in output.items():
        path=ROOT/name;existing=sha(path) if path.exists() else None
        expected=(old_result or {}).get('output_sha256',{}).get(name,before['snapshot'].get(name))
        if existing and existing!=hashlib.sha256(raw).hexdigest() and existing!=expected:
            raise ValueError('User-modified output, review before overwrite: '+name)
    for name,raw in output.items():save(ROOT/name,raw)
    hashes={name:sha(ROOT/name) for name in output}
    for name,digest in before['protected'].items():
        if sha(ROOT/name)!=digest:raise ValueError('Protected file changed '+name)
    result={'state':'partial','integration_checks':'PASS','packages':package_counts,'record_count':len(products),
        'new_records':251,'original_passports_retained':179,'comparison_cards':601,'passport_count':len(cards),
        'new_record_action':'registry_only_pending_identity_check','complete_passports':0,
        'source_count':len(sources),'claim_count':len(claims),'claim_statuses':dict(Counter(r['status'] for r in claims)),
        'task007_claim_statuses':dict(Counter(r['status'] for r in tables['claims.csv'])),
        'task007_source_rows':len(tables['sources.csv']),'task007_unique_source_ids':len(source_seen),
        'source_id_collisions_resolved':len(mapping),'source_mapping':mapping,'link_count':len(links),
        'provided_links':425,'prior_links':12,'own_links':2,'identity_questions':len(questions),
        'identity_questions_csv':64,'markdown_questions':len(md_questions),'name_overlap_groups':len(name_overlaps),
        'classifications_I':dict(Counter(r['classification_I'] for r in coverage)),
        'original_kinds':dict(Counter(r['kind'] for r in products)),
        'web_checks':dict(Counter(r['state'] for r in web_rows)),
        'provided_access_limitations':dict(Counter(access_level(r['limitations']) for r in tables['sources.csv'])),
        'registry_statuses':dict(Counter(r['registry_status_reported'] for r in registry)),
        'registry_mapping_statuses':dict(Counter(r['mapping_status'] for r in registry)),
        'stage_results':stage_results,'unresolved_references':len(errors),'working_model_sha256':sha(ROOT/'models/sbertech.archimate'),
        'output_sha256':hashes,'material_sha256':audit['material_sha256'],
        'specification_sha256':audit['specification_sha256'],
        'web_observations_sha256':sha(ROOT/'research/task-007-web-observations.json'),
        'resolution_sha256':sha(ROOT/'research/task-007-resolution.json'),
        'idempotent':old_result is not None and hashes==old_result['output_sha256']}
    save_json(REPORTS/'result.json',result)
    print(json.dumps({k:result[k] for k in ['state','record_count','source_count','claim_count','link_count','identity_questions','web_checks','idempotent']},ensure_ascii=False))

def access_level(text):
    s=text.casefold()
    if any(x in s for x in ['не открыт','не откры','недоступ','не удалось','не получен']):return 'access_limited'
    if any(x in s for x in ['фрагмент','поисков','индексирован']):return 'indexed_fragment'
    if any(x in s for x in ['открыт','полный текст','полная страница']):return 'reported_opened'
    return 'unspecified_or_other'

if __name__=='__main__':main()
