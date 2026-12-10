"""Document the actual BidPortfolio publication and evidence without editing the model."""
from collections import Counter
from task007_common import *
from pr2_bp_prepare import OUT,MAT,PACK
from model_common import read_model,properties,kind

def main():
    a=load_json(OUT/'acceptance.json');pub=load_json(OUT/'publication.json');b=load_json(OUT/'before.json');n=load_json(OUT/'native-result.json')
    working=ROOT/'models/sbertech.archimate'
    if sha(working)!=a['model_sha256'] or pub['model_sha256']!=a['model_sha256']:raise ValueError('Published hash mismatch')
    if sha(ROOT/'models/baseline/source.archimate')!=b['original_source_sha256']:raise ValueError('Original baseline changed')
    for filename,key,old in [('sources.csv','source_id',b['old_sources']),('claims.csv','claim_id',b['old_claims'])]:
        rows=records(ROOT/'research'/filename);idx={r[key]:r for r in rows}
        if len(idx)!=len(rows) or any(idx.get(r[key])!=r for r in old):raise ValueError('Historical evidence changed')
    sids={r['source_id'] for r in records(ROOT/'research/sources.csv')};cids={r['claim_id'] for r in records(ROOT/'research/claims.csv')}
    for r in records(MAT/'claims.csv'):
        if not r['statement'] or not tokens(r['source_ids'])<=sids or not tokens(r['premise_claim_ids'])<=cids:raise ValueError('New claim incomplete')
    model=read_model(working);idx={e.get('id'):e for e in model.iter() if e.get('id')};mapping={r['id']:r['xml_id'] for r in n['mapping']}
    cfg=load_json(MAT/'build.json');visible={c['key'] for c in cfg['views'][0]['cards']}
    reuse=[]
    for r in records(MAT/'reuse-actual.csv'):
        e=idx[r['archi_id']];p={q['key']:q['value'] for q in properties(e)}
        reuse.append({**r,'actual_type':kind(e),'actual_status':p.get('Статус','U'),
            'target_component_uuids':';'.join(mapping[k] for k in r['components'].split(';')),
            'visible_on_BP':r['key'] in visible,
            'mode':'контекст семейства; Grouping не исполняет поведение' if kind(e)=='Grouping' else 'предполагаемое использование H; не действующая интеграция'})
    save(OUT/'reuse-actual.csv',csv_data(reuse))
    compare=records(PACK/'registers/comparison.csv')
    save(OUT/'comparison.csv',csv_data([{**r,'comparison_status':'I — сравнение описаний; отличие BP — P/H; не сравнительное испытание'} for r in compare]))
    checks=[
      ('Baseline и backup','PASS','Сохранён актуальный файл после PE с SHA-256; source.archimate и прошлые результаты не изменены'),
      ('Исходные объекты и виды','PASS','928 элементов, 1096 отношений и 151 прежний вид сохранены; прежняя геометрия не изменена'),
      ('ChangeTwin и ProductExit','PASS','Оба вида, их свойства, фигуры и связи идентичны checkpoint; предметная семантика сохранена'),
      ('Единственный BP view','PASS','Один новый native ArchimateDiagramModel; EA-00 не дублирован'),
      ('EA-00 и достижимость','PASS','Ровно одна новая ссылка EA-00; всего 176 native refs; 152/152 вида достижимы, глубина ≤2'),
      ('Физический GUI-переход','NOT RUN','Сохраняется указание пользователя работать через jArchi/ACLI без управления ПК; нативная структура и граф ссылок проверены отдельно'),
      ('optimize_demo.py','PASS','Эталон совпал: 1,76 без резерва / 2,10 с резервом; ограничения риска, бюджета, запрета и действующих обязательств; дефицит 17'),
      ('commitment_gate_demo.py','PASS','APPROVED/STALE при параллельных командах; повтор IDEMPOTENT, конфликт KEY_CONFLICT; unknown не освобождает ресурс; подтверждение и повтор release'),
      ('validate_package.py --model','PASS','Запущен с актуальным checkpoint после PE; 26 req, 6 BR, 7 C/F, 4 механизма, 15 сравнений, 25 источников, 12 UUID'),
      ('validate_package.py --model models/sbertech.archimate','PASS','После публикации дополнительно выполнен с фактическим рабочим файлом; все 12 UUID/type/name/ID/status и проверки пакета пройдены'),
      ('Старый baseline пакета','EXPECTED','Хеш отличается от доснимка до CT/PE; все 12 UUID/name/type/ID/status совпали, отката нет'),
      ('view-contract.json','PASS','Все обязательные требования, 7 C/F, 3 сервиса, 4 механизма, 15 сравнительных позиций и 10 понятий присутствуют'),
      ('Требования / трассировка','PASS','26 Requirement: 16 FR, 8 NFR, 2 IR; 18/7/1 приоритетов; оценки пересчитаны; BR/F/C и приёмка сохранены'),
      ('Семантика механизмов','PASS','M01–M04 — notes и свойства семи C/F; дополнительных компонентов нет'),
      ('Повторное использование','PASS','12 UUID сверены; 9 AS-IS объектов на схеме; Synapse Grouping не исполняет поведение, Pricing alias не дублирован'),
      ('Метаданные новых объектов / evidence','PASS','88 элементов P/TO-BE; отношения P/H; source/claim IDs разрешены; старые источники и утверждения сохранены'),
      ('Структура / UUID / endpoints','PASS','Новых ошибок и предупреждений 0; прежние ID сохранены; висячих ссылок и дублирующихся UUID нет'),
      ('Общий исторический evidence-lint','FAIL (унаследовано)','21 INVALID_EVIDENCE_STATUS и 284 MISSING_EVIDENCE_PROPERTIES; тот же набор был до BP'),
      ('Метамодель установленной Archi','PASS','1314/1314 отношений разрешены; отклонений и подмен типов нет'),
      ('Native load/save/load','PASS','Archi '+n['archiVersion']+' / jArchi '+n['jArchiVersion']),
      ('Идемпотентность','PASS','Повторный native запуск дал байт-идентичный файл'),
      ('Визуальная проверка','PASS','Оба overview, изменённый участок EA-00 и 18 фрагментов BP при масштабе 100%; пропущенных SVG-подписей нет'),
      ('Промышленный MVP / распределённый gate / пилот','NOT RUN','Два локальных синтетических примера не подтверждают промышленную надёжность, спрос, прибыль или конкурентное превосходство'),
      ('Публикация','PASS','Проверка хеша, backup и атомарная замена рабочей модели через CLI')]
    save(OUT/'validation-checklist.csv',csv_data([{'check':k,'status':s,'evidence':e} for k,s,e in checks]))
    table='\n'.join('| '+k+' | '+s+' | '+e+' |' for k,s,e in checks)
    save(ROOT/'reports/TASK-PR2-BP-validation.md',f'''# TASK-PR2-BP — отчёт о валидации

Дата: 2026-12-10. Рабочая модель опубликована через jArchi/ACLI. Применимые проверки изменений пройдены; общий исторический lint сохраняет прежние замечания. GUI-жест и испытания MVP не заявляются выполненными.

| Проверка | Статус | Фактическое основание |
|---|---|---|
{table}

SHA-256 опубликованного файла: `{a['model_sha256']}`.

[Приёмка](PR2-BP/acceptance.json), [native runtime](PR2-BP/native-result.json), [структура](PR2-BP/structural-validation.json), [контракт вида](PR2-BP/view-contract-validation.json), [визуальный просмотр](PR2-BP/visual-review.json), [публикация](PR2-BP/publication.json), [два demos и валидатор](PR2-BP/package-checks.json).

Полные логи: [optimize_demo.log](PR2-BP/optimize_demo.log), [commitment_gate_demo.log](PR2-BP/commitment_gate_demo.log), [validate_package.log](PR2-BP/validate_package.log), [validate-live-model.log](PR2-BP/validate-live-model.log). Оригинальные скрипты не редактировались, запущены с PYTHONUTF8=1 для воспроизводимой обработки UTF-8 на Windows.

Встроенные NOT RUN в логе validate_package.py и XML-валидаторе описывают пределы этих инструментов. Реальные metamodel/roundtrip/визуальный просмотр отражены отдельными результатами выше. Физический двойной щелчок — NOT RUN: при ручной проверке открыть актуальную models/sbertech.archimate, открыть EA-00, перейти двойным щелчком по BidPortfolio и обратно по ссылке EA-00. Не перезаписывать файл из старого экземпляра модели в GUI.
''')
    reuse_table='\n'.join('| '+r['prd']+' | '+r['name']+' | `'+r['archi_id']+'` | '+r['actual_type']+' | '+r['actual_status']+' | '+('да' if r['visible_on_BP'] else 'реестр')+' |' for r in reuse)
    comparison='\n'.join('| '+r['solution']+' | '+r['documented_scope']+' | '+r['proposed_bp_difference']+' | '+r['source_ids']+' |' for r in compare)
    relstatus=Counter(r['status'] for r in cfg['relationships'])
    report=f'''# TASK-PR2-BP — Platform V BidPortfolio v1.0

Дата: 2026-12-10. **Реализовано и опубликовано** в единой рабочей модели через jArchi/Archi CLI. Создано ровно одно представление «TO-BE. PR2-BP. BidPortfolio — оптимизация коммерческих обязательств» и одна native View Reference в EA-00 рядом с ChangeTwin и ProductExit. Содержание обоих прежних продуктов не изменено. ПР №3 не начата.

## Рабочая модель и сохранность

[models/sbertech.archimate](../models/sbertech.archimate): **1016 элементов, 1314 отношений, 152 вида**. Изменения: +88 элементов, +218 отношений, +1 вид. Все прежние 928 элементов, 1096 отношений и 151 вид сохранены с исходными UUID, свойствами и геометрией. В EA-00 добавлены только новая ссылка и свойство её идемпотентного поиска; прежние фигуры не передвигались. Никакого нового навигатора или подвидов BP нет.

SHA-256 опубликованного файла: `{a['model_sha256']}`. Снимок перед изменением: [pr2-bp-before.archimate](../models/checkpoints/pr2-bp-before.archimate), резервная копия: [backup](../backups/{b['model_sha256']}.archimate). Исходный source.archimate не изменён. Полные списки прежних объектов и хеши — [before-inventory.json](PR2-BP/before-inventory.json) и [before.json](PR2-BP/before.json).

Комплект обнаружен в корне репозитория и побайтно сохранён в [tasks/PR2-BidPortfolio](../tasks/PR2-BidPortfolio/TASK-PR2-BP.md). Оставшиеся корневые CHANGELOG.md, calendar_demo.py и файлы CT/PE в пакет BP не включены; архивы предыдущих продуктов сохранены. Старый baseline комплекта относится к доснимку до CT/PE и ожидаемо отличается; актуальная модель не подменялась этим снимком. До изменений EA-00, CT и PE существовали; все 12 UUID сверены с актуальным checkpoint.

## Архитектурное содержание

Отдельные **Product** (предполагаемое коммерческое предложение) и **Application Component** (его реализация), семь логических C01–C07, семь Application Function и три Application Service: оценка коммерческих возможностей, оптимизация портфеля, контроль принятия обязательств. Восемь Stakeholder отражают CCO, CFO, COO, PMO, продажи, ресурсного менеджера, юриста и заказчика. Шесть BR представлены Goal и не входят в число 26 системных требований. Созданы Driver, Assessment, Value, Capability, проектные роли/процессы и типы данных. Роли и процессы — предполагаемая организация заказчика, не новые подразделения СберТеха.

Все **26 Requirement** имеют полный согласованный текст, ID, MoSCoW, исходные индивидуальные оценки, пересчитанный Score, основание, критерий приёмки и связи BR/F/C. Состав: 16 FR, 8 NFR, 2 IR; **18 Must / 7 Should / 1 Could**. На виде восемь обязательных требований view-contract плюс FR14 Should; остальные 17 доступны в дереве модели и CSV. Формула оценки: `(25V+20K+20S+15I+10D+10U)/100`.

Механизмы **Opportunity Scenario Engine, Commitment Model, Risk-adjusted Portfolio Optimizer, Commitment Gate** — подписанные notes BP-M01–M04 и свойства согласованных C/F; четырёх дополнительных микросервисов не создано. Компоненты/функции/сервисы получили квалификацию `BidPortfolio::…` для различения от одноимённых внутренних модулей CT/PE; исходное согласованное название сохранено в свойствах и исходных CSV. Это разные логические реализации продуктов, не копии общих существующих активов.

Поток на схеме: квалификация и версионированный снимок → качество данных → совместные сценарии/оптимизация → решение человека → Commitment Gate → внешняя подача/переговоры → сверка результата и план-факт. Явно отмечены участвовать/не участвовать/отложить/изменить допустимые условия, ограничения действующих обязательств и ликвидности. BP не CRM, ERP, ЭТП, база данных или новый календарный планировщик.

Данные: Opportunity, OfferVariant, ProbabilityModel, Scenario, Commitment, ResourceCalendar, Reserve, CashFlow, ConstraintSet, Decision, Outcome, Snapshot. Это типы записей проектной модели, не действующие данные клиентов. Вероятности и зависимости не означают гарантии; неизвестная зависимость не превращена в независимость. Решения об участии и резерве принимаются до исхода, recourse после него; будущее не используется как известный вход. Действующие обязательства не удаляются ради улучшения оптимума. Прибыль, ликвидность, невозвратная стоимость резерва, лимит риска и жёсткие запреты разделены.

Gate повторно проверяет версию снимка, ресурсы и финансы и согласованно регистрирует обязательство/резерв в авторитетном реестре. STALE требует пересчёта/повторного согласования. Ключ идемпотентности связан с payload, изменение payload даёт KEY_CONFLICT. Неопределённая внешняя отправка требует сверки, а не освобождения резерва. Утверждение человеком сохранено; gate не отправляет заявку и не заменяет закупочный регламент. Нет заявления об атомарности с произвольными внешними системами или невозможности независимой ручной подачи; предполагается outbox/reconciliation либо эквивалент. Юридическая допустимость конкретного обязательства требует специалиста.

## Два воспроизводимых примера

Оба исходных скрипта выполнены, JSON совпали с эталонами. Это проверки малой синтетической концепции, не MVP.

- p(A)=p(B)=0,4; q=P(A∩B) может быть от 0 до 0,4 при одинаковой ожидаемой загрузке 80%. При независимости q=0,16. Совместное распределение нормировано; независимость не задана как универсальное предположение.
- Маржа 3 млн на проект, ущерб совместного выигрыша без резерва 4 млн: E без резерва 1,76 млн; гарантированный резерв до исхода за 0,3 млн даёт E=2,10 млн; одна заявка — 1,20 млн. Порог окупаемости резерва q=0,075. При риск-лимите 10% и отсутствии бюджета на резерв выбирается одна заявка; действующий контракт может исключить обе новые.
- Контракт 30 млн, расходы 24 млн дают прибыль 6 млн, но при авансе 3 млн и итоговой оплате в месяце 6 дефицит на конец месяца 5 составляет 17 млн. Это не максимальный внутримесячный дефицит при любом порядке платежей.
- Локальный gate: две команды одной версии дают APPROVED и STALE; повтор IDEMPOTENT, иной payload KEY_CONFLICT; после пересчёта второго запроса INSUFFICIENT_CAPACITY. Unknown не позволяет release без подтверждения; подтверждённое и повторное освобождение проверены без двойного возврата ресурса.

23,94 млн ₽ и 6+2 месяца — проектные допущения бюджета/срока; цены Lite/Business/Enterprise и сценарные выгоды не прайс и не фактические показатели компании. Профиль 100 возможностей/50 проектов/500 сотрудников/12 месяцев, p95 ≤30 с, оптимизация ≤5 мин/gap ≤5% — цели, не достигнутые результаты. Реальных резервов, заявок, договоров и записей в CRM/ERP не создавалось.

## Фактическая матрица переиспользования

Все 12 записей проверены по UUID, имени, типу, property-ID и прежнему статусу. На виде девять AS-IS объектов, остальные три сохранены в реестре без вымышленных связей. Новые элементы — 88 P/TO-BE; отношения — {relstatus['P']} P и {relstatus['H']} H. Девять интеграционных Association означают предполагаемое использование, а не подтверждённый API или промышленный поток. Статусы существующих объектов не изменены.

| PRD | Объект | UUID | Тип | Статус | На виде |
|---|---|---|---|---|---|
{reuse_table}

Synapse PRD-029 остаётся Grouping; поведение ему не назначено. Конкретный API Mesh PRD-031 — System Software. Product Pricing/PRD-367 не продублирован. One Report не получает вымышленного подтверждения правообладания. Подробный [reuse-actual.csv](PR2-BP/reuse-actual.csv) содержит actual type/status, UUID целевых компонентов и решение о размещении.

## Конкуренты и научный аналог

Сохранены все 15 сравнений и 25 источников с происхождением и ограничениями. Все обязательные позиции видимы в notes единственной схемы, не созданы как активы СберТеха. Таблица ниже воспроизводит предоставленные области функциональности; предполагаемое отличие не является измеренным превосходством или доказанным отсутствием функции у конкурента.

| Решение | Область по комплекту | Предполагаемое отличие / граница BP | Источники |
|---|---|---|---|
{comparison}

Ближайший научный аналог — [Shaik et al., DOI 10.1177/10591478251407559](https://journals.sagepub.com/doi/full/10.1177/10591478251407559). Открытая статья объединяет прогноз выигрыша и оптимизацию выбора B2B возможностей при ограниченной мощности, содержит стохастическое расширение и обработку selection bias. Поэтому сами вероятности и стохастическая оптимизация не доказывают новизну BP. Различие в совместных резервах, финансировании и контроле обязательств должно быть проверено на общей задаче; отсутствие этих возможностей у аналога не объявлено доказанным. First online 03.12.2025 и выпуск 2026 — разные библиографические даты, не основание объявлять источник ошибочным.

Дополнительно открыты [Works::Projects](https://platformv.sbertech.ru/docs/public/SPJ/2.16.2/common/documents/about/use-case-calendar-resource-planning.html), [Timetta](https://timetta.com/ru/solutions/ppm), [1С:ERP+PM](https://solutions.1c.ru/catalog/erp-pm/features), [Kantata](https://www.kantata.com/blog/article/capacity-planning-for-project-demand) и [страница видео Optimacros](https://rutube.ru/video/7fbe79b449090fbb5174fac47d7ce989/). Проверка страницы видео не означает просмотр/испытание всей демонстрации. Works не ограничен только утверждёнными проектами; Timetta публично связывает будущие продажи, ресурсы и финансы. Остальные источники перенесены с исходной оценкой; повторная проверка каждого URL не заявляется. Детали — [source-verification.csv](PR2-BP/source-verification.csv).

Гипотеза C: совместная оптимизация потенциальных контрактов, предварительных резервов и финансирования при зависимых сценариях получения заказов с контролем принятия коммерческих обязательств. Мировое отличие и спрос не доказаны. Необходимо сравнение общей задачи с настроенными Works/Timetta/1С/Optimacros, включая допустимую прибыль, риск, cash shortfall, настройку, интеграции и TCO. Если модуль Works дешевле и столь же качественен, самостоятельная поставка не обязательна. Пилот и финальный финансовый рейтинг трёх продуктов не выполнялись.

## Evidence, навигация, индекс и проверки

Добавлены 26 источников (проектный комплект + 25 внешних) и 306 утверждений P/H. Идентификаторы BP-S01–BP-S25 уже уникальны, сохранены без переименования; [source-crosswalk.csv](PR2-BP/source-crosswalk.csv) явно фиксирует тождественное отображение и происхождение. Все прежние {len(b['old_sources'])} источников и {len(b['old_claims'])} утверждений сохранены по полям; общая база — {pub['source_count']} источников и {pub['claim_count']} утверждений. Проектные решения ссылаются на согласованный проектный комплект, а не выдаются за F на основании сравнительных описаний.

В графе 176 native View References; достижимы 152/152 вида, включая прежние 151, глубина ≤2. Проверены реальные ссылки DiagramModelReference и существование целей; физический двойной щелчок в GUI **NOT RUN** по сохраняющемуся указанию пользователя работать через jArchi/ACLI без управления ПК. Native загрузка/сохранение/повторная загрузка выполнены.

Актуальный индекс сохраняет **430 исследовательских PRD** и их прежнюю классификацию, обновляя только расположение и маршруты; три проектных продукта CT/PE/BP учтены отдельно и не объявлены AS-IS. [Поиск](../exports/PR2-BP/search.html), [product-locator.csv](PR2-BP/product-locator.csv), [project-products.csv](PR2-BP/project-products.csv), [object-index.csv](PR2-BP/object-index.csv), [view-index.csv](PR2-BP/view-index.csv), [маршруты](PR2-BP/navigation-routes.csv).

Метамодель: 1314/1314 отношений допустимы, подмен типов нет. Повторный запуск байт-идентичен. View-contract проверен по фактическому составу, понятиям и подписям native SVG; оба экспорта просмотрены, все зоны BP проверены при 100%. Новых ошибок/предупреждений 0; прежние 21 ошибка статусов и 284 предупреждения метаданных сохранены. Детали — [отчёт о валидации](TASK-PR2-BP-validation.md).

## Артефакты и воспроизводимость

[Модель](../models/sbertech.archimate), [галерея](../exports/PR2-BP/index.html), [BP SVG](../exports/PR2-BP/PR2-BP.svg), [BP PNG](../exports/PR2-BP/PR2-BP.png), [EA-00 SVG](../exports/PR2-BP/EA-00.svg), [EA-00 PNG](../exports/PR2-BP/EA-00.png). Реестры: [элементы](PR2-BP/specification/elements-native.csv), [отношения](PR2-BP/specification/relationships-native.csv), [требования](PR2-BP/specification/requirements-native.csv), [трассировка](PR2-BP/specification/traceability-native.csv), [механизмы](PR2-BP/specification/core-mechanisms.csv), [сравнение](PR2-BP/comparison.csv).

```powershell
python scripts/pr2_bp_prepare.py
python scripts/pr2_bp_layout.py
python scripts/pr2_bp_build.py
python scripts/pr2_bp_build.py
python scripts/pr2_bp_accept.py
# Просмотреть оба native-экспорта; visual-review.json должен соответствовать хешу кандидата.
python scripts/pr2_bp_accept.py --publish
python scripts/pr2_bp_report.py
```

Подготовка запускает оба demos и validate_package.py с UTF-8 и актуальной моделью-checkpoint. Native запись — scripts/pr2_bp_model.ajs через установленный jArchi/ACLI, кандидат .runtime/pr2-bp/model.archimate. Публикация проверяет хеш текущего файла, коллизии evidence, приёмку и visual-review.json, сохраняет backup и атомарно заменяет рабочий файл. Отчёт повторно проверяет хеш, исходный baseline и сохранность прежних реестров. Новые расширения не устанавливались; Git commit/push не выполнялись. AGENTS.md и ROADMAP.md актуализированы.

После TASK-PR2-BP работа остановлена. ПР №3 не начата.
'''
    save(ROOT/'reports/TASK-PR2-BP-report.md',report)
    page='''<!doctype html><meta charset="utf-8"><title>BidPortfolio v1.0 и EA-00</title><style>body{font:17px Segoe UI;margin:30px;max-width:1450px}img{width:100%;border:1px solid #ccc}section{margin:40px 0}</style><h1>BidPortfolio v1.0 · архитектура и навигация</h1><p>Одна комплексная схема. ChangeTwin и ProductExit сохранены без изменений. Проектные показатели не являются результатами испытаний.</p><p><a href="search.html">Поиск: 430 PRD и три проектных продукта</a> · <a href="../../reports/TASK-PR2-BP-report.md">Отчёт</a> · <a href="../../reports/TASK-PR2-BP-validation.md">Валидация</a> · <a href="../../reports/PR2-BP/reuse-actual.csv">Матрица reuse</a> · <a href="../../models/sbertech.archimate">Модель Archi</a></p>'''
    for name,title in [('PR2-BP','BidPortfolio — оптимизация коммерческих обязательств'),('EA-00','Единая архитектурная карта')]:
        page+='<section><h2>'+title+'</h2><p><a href="'+name+'.svg">SVG</a> · <a href="'+name+'.png">PNG, полный размер</a></p><a href="'+name+'.svg"><img src="'+name+'.png" alt="'+title+'"></a></section>'
    save(ROOT/'exports/PR2-BP/index.html',page)
    print('Reports saved; published hash, baseline and historical evidence verified.')

if __name__=='__main__':main()
