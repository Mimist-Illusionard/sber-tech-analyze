"""Produce the detailed consolidation report from checked live artifacts."""
from collections import Counter
import subprocess
import sys
from task007_common import *

def md_table(headers,rows):
    clean=lambda x:str(x).replace('|','\\|').replace('\n',' ')
    return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join(
        '| '+' | '.join(clean(v) for v in row)+' |\n' for row in rows)+'\n'

def main():
    result=load_json(REPORTS/'result.json');before=load_json(REPORTS/'before.json');audit=load_json(REPORTS/'audit.json')
    for path,digest in {**result['output_sha256'],**result['material_sha256'],**result['specification_sha256'],**before['protected']}.items():
        if sha(ROOT/path)!=digest:raise ValueError('File receipt mismatch '+path)
    if not result['idempotent']:raise ValueError('Repeat build before reporting PASS')
    if sha(before['external_source'])!=before['external_sha256']:raise ValueError('Baseline changed')
    tests=(REPORTS/'tests.txt').read_text(encoding='utf-8')
    if not re.search(r'Ran 66 tests.*\n\s*\nOK\s*$',tests,re.S):raise ValueError('Expected full successful test protocol')
    claims=records(ROOT/'research/claims.csv');sources=records(ROOT/'research/sources.csv')
    old_claim_ids={r['claim_id'] for r in before['old_claims']}
    quality=[]
    for r in claims:
        if r['status']=='I' and not r['premise_claim_ids']:
            quality.append({'issue_id':'PREMISE-'+r['claim_id'],'severity':'REVIEW','registry':'claims',
                'record_id':r['claim_id'],'origin':'previous' if r['claim_id'] in old_claim_ids else 'TASK-007',
                'issue':'Вывод I без машинной ссылки premise_claim_ids',
                'action':'Проверить rationale и источники; добавить явные предпосылки только по доказательствам, не автоматически.'})
    for r in sources:
        if not r['excerpt']:
            quality.append({'issue_id':'LOCATOR-'+r['source_id'],'severity':'REVIEW','registry':'sources',
                'record_id':r['source_id'],'origin':'accumulated',
                'issue':'excerpt пуст: точность основания проверять по locator и истории наблюдений',
                'action':'Не объявлять ошибкой/ложным фактом только по пустому полю; вычитать указанный фрагмент при следующей проверке.'})
    save(DEST/'evidence-quality-review.csv',csv_data(quality))
    issues=[
        ('N-001','S-119–S-142 (22 ID)','resolved','Один ID обозначал разные URL в локальной базе и пакетах.',
         'Явное решение пользователя: локальные ID сохранены, входящим назначены S-664–S-685; исходные строки и ссылки прослеживаются через crosswalk.'),
        ('N-002','PRD-074;PRD-180','documented_name_scope_only','DPM / Works::Orchestra R.',
         'T7V-006: прямое альтернативное название DPM 2.18.0; оба ID сохранены. Версии, поставки, юридическое соответствие дополнительно проверять.'),
        ('N-003','PRD-018;PRD-019','documented_name_scope_only','Ocean DB / О.К.Е.А.Н. ранее identity_pending.',
         'T7V-014: страница Ocean DB 1.2.0 прямо связывает названия. Первичная запись №33689 недоступна (T7V-017); полного тождества всех артефактов не заявлено.'),
        ('N-004','PRD-055','U','Заявление о собственной разработке Wiki и историческая установка с GitLab.',
         'Свидетельства разных версий сохранены. Не выводить ни текущий форк, ни независимость всего исторического ядра.'),
        ('N-005','PRD-045;PRD-142','U','IAM / IAM SE; юридическое имя и техническая поставка.',
         'Не объединять без версии, кода и дистрибутива. KCSE/AUTH и внешняя основа не равны одной лицензии автоматически.'),
        ('N-006','PRD-047;PRD-048;PRD-212','U','SOWA / Pro / AI / AI Agent — разные уровни.',
         'Альтернативное имя Pro, AI-шлюз и встроенный агент учитываются отдельно; происхождение и поставки проверять по версиям.'),
        ('N-007','PRD-022;PRD-231','U','RDH / RDSH и различная описанная технологическая основа.',
         'Оба ID сохранены; сходство назначения не доказательство одинакового кода, прав или редакции.'),
        ('N-008','PRD-021;PRD-220','U','DMS / DTMS — похожие названия.',
         'Не объединять DataMarts и компонент OLAP Analytics; сверить SWIDTAG/дистрибутив и документы версии.'),
        ('N-009','PRD-111;PRD-112','U','Configuration / Application Configuration Manager, CFG.',
         'Общее обозначение/перечень — повод проверить, а не автоматическое слияние.'),
        ('N-010','PRD-077;PRD-153;PRD-198;PRD-199;PRD-200;PRD-155;PRD-078;PRD-201;PRD-069','U','AI-семейства, клиенты и редакции.',
         'Не считать отдельными движками/коммерческими продуктами каждый клиент; единый Desktop не устанавливает общую кодовую базу с Cloud.'),
        ('N-011','PRD-082;PRD-398;PRD-116;PRD-117;PRD-118;PRD-119','U','CE, открытые репозитории и лицензирование.',
         '15 строк лицензий: 3 F, 1 I, 11 U; F может относиться к имени лицензии из фрагмента. OSI и текст конкретной версии отдельно. LICENSE DataSpace самостоятельно не получен.'),
        ('N-012','PRD-124–129;PRD-146;PRD-401','U','Правообладание, upstream, совместимость и дистрибуция.',
         '9 строк rights-and-distribution сохранены; витрина и публикация кода не доказывают исключительные права. Для SberJazz T7V-011 подтверждает сублицензионную модель оферты, не права на весь код.'),
        ('N-013','PRD-134;PRD-426;PRD-167;PRD-430','U','Маяк и внутренние порталы: похожие имена, разные контексты.',
         'Инсталляции/исторические инструменты не переносить на текущий стек всей компании; фактическое состояние 2026 требует отдельной проверки.'),
        ('N-014','94 registry_number','partial','Вторичное зеркало: 93 active, 1 excluded; два соответствия I на уровне семейства.',
         'Все 94 сопоставления сохранены; primary check NOT RUN/INACCESSIBLE. Excluded/архивная строка не удалена и не объявлена активным продуктом.'),
        ('N-015','PRD-010','U','Pangolin 8.3.0 / PostgreSQL 18.3 в предоставленном материале.',
         'Документ и родительский индекс недоступны собственной проверке; исходное F-свидетельство сохранено с ограничением, не повышено до независимого подтверждения.'),
        ('N-016','tasks/TASK-007-deep-works/research.md','out_of_scope_preserved','В исходном файле есть раздел о будущих концепциях.',
         'Материал не удалён, но не принят как задание; Gap Analysis, новые идеи и требования не производились.')]
    issue_rows=[dict(zip(['issue_id','record_ids','status','issue','disposition'],x)) for x in issues]
    save(DEST/'normalization-review.csv',csv_data(issue_rows))
    changes=[]
    for name in sorted(result['output_sha256']):
        changes.append({'path':name,'action':'updated' if name in before['snapshot'] else 'created',
            'sha256':sha(ROOT/name),'purpose':'canonical_catalog_evidence_or_provenance'})
    other=['AGENTS.md','ROADMAP.md','README.md','tests/test_task006.py','tests/test_task007.py',
        'scripts/task007_common.py','scripts/task007_audit.py','scripts/task007_build.py','scripts/task007_report.py',
        'research/task-007-resolution.json','research/task-007-web-observations.json',
        'architecture/products/evidence-quality-review.csv','architecture/products/normalization-review.csv']
    changes += [{'path':p,'action':'updated' if p in before['snapshot'] else 'created','sha256':sha(ROOT/p),
        'purpose':'navigation_instructions_reproducibility_or_review'} for p in other]
    save(REPORTS/'changed-files.csv',csv_data(changes))
    output=['# TASK-007 — консолидация и проверка продуктового ландшафта СберТеха\n\n'
        'Дата среза и выполнения: **2026-12-09**. Техническая консолидация: **PASS**. '
        'Исследование AS-IS: **partial**, не complete. TASK-008 не начат.\n\n'
        'Все десять пакетов интегрированы в действующий каталог, прежние материалы сохранены. '
        '430 PRD — исследовательские записи разных уровней, не 430 самостоятельных коммерческих продуктов. '
        'Новые концепции, Gap Analysis, требования к будущим продуктам и изменения ArchiMate не выполнялись.\n\n'
        '## Аудит исходного состояния\n\n'
        'Прочитаны AGENTS.md, структура репозитория, отчёты TASK-002–006, START-TASK-007.md, '
        'консолидированное задание/README/validation, оригинальный TASK-007 и README всех десяти пакетов. '
        'Все CSV и Markdown пакетов прочитаны импортёром; индивидуальные свидетельства сохраняются полностью. '
        'Применены существующие Skills product-analysis, research-evidence, configuration-management и architecture-validation.\n\n'
        'Работа начата поверх незакоммиченных результатов TASK-006 и новых предоставленных материалов; '
        'они не удалены и не сброшены. Исходный git status и HEAD сохранены в '
        '[before.json](reports/task-007/before.json). Никаких коммитов/публикаций автоматически не сделано.\n\n'
        f'До импорта: {len(before["old_sources"])} источника, {len(before["old_claims"])} утверждение, '
        '179 продуктовых записей, 66 DISC-сопоставлений, 12 исследовательских связей, '
        'модель после TASK-005 с 39 представлениями. Предпосылки TASK-002–006 существуют; повторный импорт архивов не выполнялся.\n\n'
        f'Сохранён побайтовый снимок **{len(before["snapshot"])} файлов** в backups/task-007-before/, включая '
        'весь прежний продуктовый каталог, общие источники/утверждения и изменяемые инструкции/тест TASK-006. '
        f'Отдельно контролируются **{len(before["protected"])} защищённых файлов** моделей, backups, экспортов и прежних исследовательских реестров, '
        'а также внешний исходник baseline.\n\n'
        '## Входы и порядок консолидации\n\n']
    stages={r['stage']:r for r in result['stage_results']}
    output.append(md_table(['Пакет','Файлы','Карточки','Добавлено источников','Добавлено утверждений','Проверка'],
        [(r['package'],r['files'],r['cards'],stages[r['package']]['new_sources'],stages[r['package']]['new_claims'],'PASS') for r in result['packages']]))
    output += ['Всего: **702 исходных файла**, **601 сравнительная карточка**, **430 уникальных PRD-ID**. '
        '601 версия не заменяет 430 паспортов: повторные карточки последовательно дополняют один паспорт по ID. '
        'Сверены **9010 строк производных индексов** с origin_file/origin_row первичных CSV; несовпадений нет. '
        'Индексы не приняты за независимые доказательства. SHA-256 всех входов сохранены в audit.json/result.json.\n\n'
        'Пять архивов prerequisites TASK-002–006: SHA-256 и ZIP CRC — PASS. '
        'Десять исходных ZIP TASK-007 отсутствуют в файловой системе: собственная проверка их CRC/SHA — **NOT RUN**. '
        'Заявление сборщика о CRC сохранено как входной материал; отдельно проверены распакованные файлы, их количество, индексы и локальные SHA.\n\n'
        '## Каталог, паспорта и классификация\n\n'
        '[Единый каталог](architecture/products/README.md), [products.csv](architecture/products/products.csv), '
        '[catalog.json](architecture/products/catalog.json). Все PRD-001–430 сохранены; переименований ID, удаления и автоматического слияния нет. '
        '**179 прежних паспортов сохранены как побайтовый префикс** дополненных файлов, '
        '251 новая запись зарегистрирована как registry_only_pending_identity_check. '
        'Все 601 оригинальная карточка сохранена побайтно в provenance/task-007/<package>/comparisons/. '
        'Новые блоки рабочих паспортов нормализуют S-ID по согласованному crosswalk, оригиналы не редактируются.\n\n'
        'Ни один паспорт не complete. Исходные kind, паспортные состояния, история и все различия между редакциями остаются доступны. '
        'Классификация ниже — **I**, консервативная группировка исходного kind, не верификация коммерческого статуса. '
        'Неоднозначные составные виды сохраняются в products.csv и original_kinds результата.\n\n']
    labels={'product_or_offer_candidate':'Продукт/предложение-кандидат','family':'Семейство','edition_or_client':'Редакция/поставка/клиент/плагин',
        'component_or_feature':'Компонент/модуль/функция/утилита','library_or_package':'Библиотека/пакет','sdk':'SDK',
        'open_source_or_repository':'Открытый проект/репозиторий','external_technology_or_offer':'Внешняя технология/предложение',
        'internal_or_customer_system':'Внутренняя/клиентская система','service':'Услуга/сервис','historical':'Историческая запись','legal_record':'Юридическая запись'}
    output.append(md_table(['Группа I','Записей'],[(labels[k],v) for k,v in result['classifications_I'].items()]))
    output += ['Сохранены 66 прежних DISC-находок и crosswalk; [product-crosswalk.csv](architecture/products/product-crosswalk.csv) '
        'содержит 430 соответствий исходного PRD сохранённому PRD. '
        'Семейства GigaCode/GigaIDE, компоненты Synapse, редакции CE, сторонние библиотеки, '
        'ТехноХаб, услуги и внутренние инсталляции не сведены к единому классу коммерческого ПО.\n\n'
        '## Источники, утверждения и коллизии\n\n'
        f'Общие реестры теперь содержат **{result["source_count"]} уникальных source_id** и '
        f'**{result["claim_count"]} уникальных claim_id**. Сохранены все прежние 142/781 строки; '
        'добавлены 2133 предоставленных утверждения и 18 собственных записей проверки. '
        'Все прежние claim IDs и статусы, premise_claim_ids, ограничения и исходные тексты сохранены.\n\n'
        '579 строк предоставленных источников соответствуют 555 уникальным исходным source_id: '
        'повторные проверки и локаторы сохранены в research/task-007/source-observations.csv, '
        'а не перезаписывают прежние записи. 24 дополнительные строки истории по ID не равны новым независимым подтверждениям. '
        'Повторные URL сгруппированы в source-url-groups.csv с independent_evidence_count=not_established. '
        'Объединение URL ограничено конечным слешем; разные документы и параметры не слиты по догадке.\n\n'
        '**Найдены и разрешены 22 конфликта source_id/URL с фактическим репозиторием**, '
        'несмотря на отсутствие конфликтов в поставленном индексе относительно архивных предпосылок. '
        'Например, локальный S-119 — Postgres Pro, входящий S-119 — DropApp. '
        'По явному решению пользователя локальные ID сохранены, конфликтующим входящим источникам '
        'назначены **S-664–S-685**. Исходные ID сохранены в raw/history и crosswalk; '
        'ссылки новых утверждений, продуктовых строк и связей преобразованы согласованно. '
        'Нельзя разрешать исходный S-119 из карточки TASK-007 через прежний локальный S-119 без crosswalk.\n\n'
        '[Решение пользователя](research/task-007-resolution.json), [журнал конфликтов](reports/task-007/source-conflicts.csv), '
        '[crosswalk](architecture/products/source-crosswalk.csv), [исходная история CSV](architecture/products/history/).\n\n']
    output.append(md_table(['Статус','Предоставленные утверждения TASK-007','Вся накопленная база'],
        [(s,result['task007_claim_statuses'].get(s,0),result['claim_statuses'].get(s,0)) for s in ['F','I','H','U','P']]))
    output += ['F в аналитическом пакете подтверждает содержание документа/заявления, иногда только индексированного фрагмента. '
        'Это не независимая сертификация, испытание или достигнутый эффект. I — аналитический вывод, H — гипотеза, '
        'U — неизвестно. В TASK-007 **P — критерий проверки существующей системы**; это не проектирование будущего продукта. '
        'Сохранённые гипотезы TASK-006 не повышены до фактов.\n\n'
        '## Глубина источников и собственная проверка\n\n'
        'Классификация limitations ниже — воспроизводимая эвристика строк, а не независимый аудит доступа. '
        'Единица счёта — наблюдение из 579 предоставленных строк, не уникальный URL и не продукт.\n\n']
    output.append(md_table(['Уровень, сообщённый материалом','Наблюдений'],list(result['provided_access_limitations'].items())))
    output += ['Собственная выборочная проверка Codex: **18 попыток, 12 OPENED, 6 INACCESSIBLE**. '
        'Непроверенные остальные URL не обозначены открытыми. История аналитика отделена от '
        '[source-verification.csv](research/task-007/source-verification.csv); даты, локаторы, результаты, '
        'PRD и собственные claim IDs доступны в этом файле.\n\n'
        '- [DPM 2.18.0](https://platformv.sbertech.ru/docs/public/DPM/2.18.0/common/documents/about/about.html): '
        'прямое альтернативное имя Works::Orchestra R и компонент DPMS; вывод ограничен документом версии.\n'
        '- [Страница Ocean DB 1.2.0](https://sbertech.ru/documents/platform-v-ocean-db/1.2.0) '
        'напрямую связывает название с О.К.Е.А.Н.; рекурсивно открыты карточка и технические индексы. '
        'Первичная запись реестра №33689 по ссылке недоступна, юридический статус самостоятельно не подтверждён.\n'
        '- [PostgreSQL 18: replication](https://www.postgresql.org/docs/18/logical-replication.html) '
        'и [ограничения](https://www.postgresql.org/docs/18/logical-replication-restrictions.html): '
        'логическая репликация есть у upstream, но DDL и состояние sequence не реплицируются этим механизмом. '
        'Ограничения не перенесены автоматически на продукты вендора.\n'
        '- [Postgres Pro Enterprise 17: TDE](https://postgrespro.ru/docs/enterprise/17/tde?lang=ru): '
        'функция альтернативы документирована; открыты требования/ограничения, сравнительных измерений нет.\n'
        '- [Оферта SberJazz от 28.01.2026](https://developers.sber.ru/docs/ru/policies/jazz): '
        'АО СберТех выступает в сублицензионной модели; это не доказательство исключительных прав на весь код.\n'
        '- [Витрина решений Сбера](https://sbertech.ru/products/it-resheniya) и связанная карточка процессной аналитики '
        'открыты; наличие решения на витрине не приравнено к авторству СберТеха.\n\n'
        'Pangolin 8.3.0, LICENSE DataSpace CE, вторичное зеркало реестра и первичные реестровые страницы '
        'полностью не получены. Ошибки доступа сохранены как U; права и лицензия не придуманы. '
        'Поиск использован для перехода к официальным страницам, сниппеты не объявлены полной проверкой.\n\n'
        '## Связи, специальные таблицы и идентичности\n\n'
        '**439 исследовательских связей**: 12 прежних + 425 из девяти deep-пакетов + 2 собственных '
        'наблюдения связи названий. Все прежние link/id сохранены, origin_file/origin_row доступны. '
        'Ни одна строка не создаёт отношение ArchiMate и не доказывает административную иерархию.\n\n'
        '**89 вопросов нормализации**: 13 прежних H + 64 CSV + 12 пунктов identity-questions.md. '
        'Дополнительно сохранены **14 кластеров overlap**. Два документированных соответствия имён '
        'получили отметку documented_name_scope_only; остальные неопределённости не закрыты автоматически. '
        'По точному нормализованному имени кандидатов-дублей не найдено; это не доказывает отсутствие семантических дублей.\n\n'
        'Сохранены специальные таблицы: 78 объектов предметных областей, 5 внешних зависимостей, '
        '62 строки technology-alternatives, 7 строк package-inventory, 15 лицензий, 9 прав/дистрибуции, '
        '21 внутренняя система и 5 исторических case-metrics. Набор метрик — свидетельства конкретного кейса '
        'с ограничениями, не измеренная эффективность всего портфеля.\n\n'
        '94 записи registry-crosswalk получены из вторичного зеркала на 02.12.2026: 93 active и 1 excluded; '
        '92 сопоставления помечены предоставленным F, 2 — I (семейства GigaIDE/GigaCode). '
        'Это не 94 независимых продукта и не первичная юридическая сверка. Ни архивные имена, '
        'ни исключённая строка не удалены.\n\n'
        '### Противоречия и решения\n\n']
    output.append(md_table(['ID','Записи/область','Состояние','Вопрос','Решение / что осталось'],issues))
    output += ['Полная очередь — [research-queue.csv](architecture/products/research-queue.csv): 430 строк, '
        'сначала 157 продуктовых/семейных/редакционных/сервисных кандидатов, затем 243 компонентных/внешних/открытых записей, '
        'потом 30 исторических/внутренних/юридических записей. Это порядок проверки AS-IS, не ранжирование новых идей.\n\n'
        '## Качество доказательств и оставшиеся исследования\n\n'
        '**45 накопленных I-утверждений без premise_claim_ids** вынесены в evidence-quality-review.csv; '
        'rationale и source_ids сохранены. Неполная машинная прослеживаемость требует ручной проверки, '
        'а не автоматического заполнения предпосылок. **403 источника с пустым excerpt** также отмечены '
        'для вычитки locator/истории: пустой excerpt сам по себе не доказывает ложность записи.\n\n'
        '1. Для коммерческих решений и аналогов: сверить актуальные версии/редакции и доступность, '
        'прямую функциональную документацию обеих сторон, поставку, точные лицензии, primary registry, '
        'разработчика/правообладателя и договорную роль. Приоритетные ограничения перечислены в normalization-review.csv.\n'
        '2. Для компонентов: подтвердить границы дистрибутива, обязательность/опциональность, upstream, '
        'совместимость версий, API и зависимости; contains/component не равен отдельному SKU или лицензии.\n'
        '3. Для OSS: прочитать LICENSE конкретного commit/tag, права на зависимости и тексты уведомлений; '
        'открытый репозиторий не равен установленному OSI-статусу. Условия CE не переносятся на коммерческую редакцию.\n'
        '4. Для исторических/внутренних/заказных систем: проверить дату и контекст публикации, '
        'текущую эксплуатацию, владельца инсталляции и связь с коммерческим продуктом. '
        'Старые Jira/Bitbucket/SharePoint не объявлены текущим стеком всего предприятия.\n'
        '5. Цены, договорный SLA, TCO, миграционные затраты, реальные PoC и независимые сравнительные '
        'измерения остаются NOT RUN/U. Проверочные критерии P сохранены; тестовые результаты не придуманы.\n\n'
        'Эти пункты — исследовательские неизвестности существующего портфеля. '
        'Они не Gap Analysis, не доказанные функциональные недостатки и не требования к будущим продуктам.\n\n'
        '## Проверки\n\n']
    output.append(md_table(['Проверка','Результат','Основание'],[
        ('10 пакетов / 702 файла / 430 PRD / 601 карточка','PASS','audit.json, индексы и первичные строки'),
        ('Последовательность и ссылки после каждого импорта','PASS','10 stage_results; общий итог 0 неразрешённых явных ссылок'),
        ('Уникальность source/claim/link/product/registry keys','PASS','692 / 2932 / 439 / 430 / 94 уникальных ключа'),
        ('Сохранность 142 прежних source и 781 claim','PASS','Поля совпадают с замороженным снимком'),
        ('22 конфликтующих source_id','PASS','Решение пользователя, crosswalk, обе истории URL сохранены'),
        ('179 исходных паспортов и 601 исходная карточка','PASS','Побайтовый префикс и SHA-256 оригиналов'),
        ('Baseline, внешняя модель, все прежние виды/экспорты','PASS','98 защищённых файлов и внешний baseline без изменения'),
        ('Повторный импорт','PASS','idempotent=true; все производные файлы совпали побайтно'),
        ('Тесты TASK-001–007','PASS','66 тестов; reports/task-007/tests.txt'),
        ('Полный лицензионный/юридический аудит','PARTIAL','15 строк лицензий; primary registry частично недоступен'),
        ('Независимые испытания / цены / TCO / SLA','NOT RUN','Нет доступа к установкам, договорам или сопоставимым измерениям'),
        ('Archi CLI / метамодель / визуальная проверка','NOT RUN','Модель и диаграммы не изменялись'),
        ('Десять ZIP TASK-007: собственная CRC-проверка','NOT RUN','Архивы отсутствуют; распакованные входы проверены отдельно')]))
    output += ['Проверка ссылок охватывает явные CSV-поля product_id/product_ids, parent_id, концы связей, '
        'source_id/source_ids, claim_id/claim_ids и premise_claim_ids. Это не доказательство истинности '
        'текста и не исчерпывающая семантическая проверка произвольной прозы. '
        'Исторический тест TASK-006 теперь проверяет его точный замороженный каталог; '
        'проверки живого объединения источников и сохранности модели остались действующими.\n\n'
        '## Изменённые файлы и воспроизведение\n\n'
        '[Полный список с SHA-256](reports/task-007/changed-files.csv). '
        'Входные tasks/, prerequisites, исходное дополнение и существующие диаграммы не изменены.\n\n'
        '```text\narchitecture/products/products.csv, catalog.json, README.md  единый каталог 430 записей\n'
        'architecture/products/passports/                            накопительные паспорта\n'
        'architecture/products/provenance/task-007/                   601 исходная карточка\n'
        'architecture/products/history/                              все исходные строки CSV\n'
        'architecture/products/*crosswalk.csv, aliases.csv            идентификаторы и названия\n'
        'architecture/products/product-links.csv                      439 исследовательских связей\n'
        'architecture/products/*questions.csv, research-queue.csv     открытые вопросы\n'
        'architecture/products/normalization-review.csv               противоречия и решения\n'
        'architecture/products/evidence-quality-review.csv            очередь качества доказательств\n'
        'architecture/products/licenses.csv, rights-and-distribution.csv, registry-crosswalk.csv\n'
        'research/sources.csv, claims.csv                             общая доказательная база\n'
        'research/task-007/                                          история и собственная проверка\n'
        'research/task-007-resolution.json, task-007-web-observations.json\n'
        'backups/task-007-before/                                    состояние до импорта\n'
        'reports/task-007/                                           аудит, протоколы и SHA\n'
        'scripts/task007_common.py, task007_audit.py, task007_build.py, task007_report.py\n'
        'tests/test_task007.py, tests/test_task006.py                  18 новых и адаптация checkpoint\n'
        'AGENTS.md, ROADMAP.md, README.md                             актуальная навигация/границы\n```\n\n'
        '```powershell\npython -X utf8 scripts/task007_audit.py\npython -X utf8 scripts/task007_build.py\n'
        'python -X utf8 scripts/task007_build.py\n'
        'python -X utf8 scripts/task007_report.py --run-tests\n```\n\n'
        'Для генерации отчёта сохраняется полный тестовый протокол reports/task-007/tests.txt. '
        'Рабочий кандидат собирается в .runtime/task-007-candidate/, проверяется до публикации; '
        'пользовательские изменения управляемых файлов блокируют перезапись. '
        'Исходный снимок не пересоздаётся при повторе. Скрипты не вызывают Archi/ACLI.\n\n'
        f'Контрольная сумма рабочей модели: `{result["working_model_sha256"]}`.\n\n'
        '## Решение о готовности\n\n'
        'Консолидация предоставленных материалов выполнена и проверена. Исследование портфеля '
        'остаётся **partial** из-за неполной первичной/версионной/лицензионной проверки, '
        'открытых вопросов идентичности и отсутствия независимых измерений. '
        'Наличие 430 паспортов не служит основанием для complete. '
        'Работа остановлена перед TASK-008; дальнейшее задание ожидается отдельно.\n']
    save(ROOT/'TASK-007-report.md',''.join(output))
    changes.append({'path':'TASK-007-report.md','action':'created','sha256':sha(ROOT/'TASK-007-report.md'),'purpose':'detailed_report'})
    for folder,purpose in [(SNAP,'pre_import_backup'),(REPORTS,'audit_or_test_protocol')]:
        for path in sorted(folder.rglob('*')):
            if path.is_file() and path.name not in {'changed-files.csv','report-result.json'}:
                changes.append({'path':relative(path),'action':'created','sha256':sha(path),'purpose':purpose})
    save(REPORTS/'changed-files.csv',csv_data(changes))
    save_json(REPORTS/'report-result.json',{'state':'partial','report_sha256':sha(ROOT/'TASK-007-report.md'),
        'changed_file_manifest_sha256':sha(REPORTS/'changed-files.csv'),
        'test_log_sha256':sha(REPORTS/'tests.txt'),'checks':66,
        'quality_issues':len(quality),'normalization_issues':len(issues)})
    print('TASK-007-report.md written; technical checks PASS, research partial.')

if __name__=='__main__':
    if '--run-tests' in sys.argv:
        process=subprocess.run([sys.executable,'-X','utf8','-m','unittest','discover','-s','tests','-v'],cwd=ROOT,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        save(REPORTS/'tests.txt',process.stdout)
        if process.returncode:print(process.stdout.decode('utf-8'));sys.exit(process.returncode)
    main()
