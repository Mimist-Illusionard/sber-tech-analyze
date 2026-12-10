"""Produce evidence, implementation and validation reports from the published PE model."""
from collections import Counter
import html
from task007_common import *
from pr2_pe_prepare import OUT,MAT,PACK,SOURCE_ID

def main():
    a=load_json(OUT/'acceptance.json');pub=load_json(OUT/'publication.json');b=load_json(OUT/'before.json');n=load_json(OUT/'native-result.json')
    if sha(ROOT/'models/sbertech.archimate')!=a['model_sha256'] or pub['model_sha256']!=a['model_sha256']:raise ValueError('Published hash mismatch')
    if sha(ROOT/'models/baseline/source.archimate')!=b['original_source_sha256']:raise ValueError('Original baseline changed')
    for filename,key,old in [('sources.csv','source_id',b['old_sources']),('claims.csv','claim_id',b['old_claims'])]:
        rows=records(ROOT/'research'/filename);idx={r[key]:r for r in rows}
        if len(idx)!=len(rows) or any(idx.get(r[key])!=r for r in old):raise ValueError('Historical evidence changed')
    source_ids={r['source_id'] for r in records(ROOT/'research/sources.csv')};claim_ids={r['claim_id'] for r in records(ROOT/'research/claims.csv')}
    for r in records(MAT/'claims.csv'):
        if not tokens(r['source_ids'])<=source_ids or not tokens(r['premise_claim_ids'])<=claim_ids:raise ValueError('New claim reference unresolved')
    compare=records(PACK/'registers/comparison.csv')
    save(OUT/'comparison.csv',csv_data([{**r,'global_source_ids':';'.join('PE-'+k for k in r['source_ids'].split(';')),
        'comparison_status':'I — сравнение предоставленных описаний; отличие PE является P/H, не измеренным превосходством'} for r in compare]))
    cross=records(ROOT/'reports/task-008/product-model-crosswalk.csv')
    save(OUT/'overlap-audit.csv',csv_data([{**r,'pe_decision':'Повторное использование основного UUID; существующий аспект/alias сохранён без объединения и новых дублей'} for r in cross if r['product_id'] in {'PRD-091','PRD-366','PRD-092','PRD-367','PRD-109','PRD-350'}]))
    checks=[
      ('Baseline и резервная копия','PASS','Снимок текущей модели после CT, content-addressed backup; исходный source.archimate не изменён'),
      ('Исходные объекты и виды','PASS','841 элемент и 889 отношений не изменены; все 150 прежних видов сохранены'),
      ('ChangeTwin','PASS','Все свойства, фигуры и связи CT view семантически идентичны checkpoint'),
      ('Ровно один PE view / один EA-00','PASS','Один новый native ArchimateDiagramModel; в EA-00 ровно одна новая ссылка, прежние фигуры и свойства сохранены'),
      ('Навигация','PASS','174 native View References; достижимы 151/151 вида, включая 150 прежних; глубина ≤2'),
      ('GUI-переход двойным щелчком','NOT RUN','Сохраняется указание пользователя работать через jArchi/ACLI без управления ПК; граф ссылок проверен отдельно'),
      ('optimize_demo.py','PASS','Эталон совпал: 5 млн ₽/год, NPV 6,416126 млн; неизвестная зависимость и запреты обработаны'),
      ('calendar_demo.py','PASS','Эталон совпал: лучший из перечисленных месяц 10, NPV 9,347112 млн; месяц 11 −6,033593 млн; отказ при запрете, unknown и бюджете'),
      ('validate_package.py --model checkpoint','PASS','26 требований; 6 BR; 7 C/F; 4 механизма; 17 сравнений; 35 источников; 14 UUID/type/name/ID/status'),
      ('Отличие от старого baseline комплекта','EXPECTED','SHA не совпадает с доснимком до CT; используется актуальный checkpoint после CT, все 14 UUID совпали'),
      ('view-contract.json','PASS','Все обязательные требования, 7 C/F, 3 сервиса и 4 механизма видимы; все 7 обязательных конкурентов в notes'),
      ('Системные требования','PASS','26 native Requirement: 16 FR, 8 NFR, 2 IR; 18 Must / 7 Should / 1 Could; баллы пересчитаны, тексты и приёмка сохранены'),
      ('Доказательность','PASS','87 новых элементов P/TO-BE; отношения P/H; все source_id/claim_id разрешаются; старые источники/утверждения сохранены'),
      ('XML, UUID, endpoints, сохранность','PASS','Структурный валидатор пройден; новых проблем 0'),
      ('Унаследованный evidence-lint','FAIL (унаследовано)','21 INVALID_EVIDENCE_STATUS и 284 MISSING_EVIDENCE_PROPERTIES; тот же набор был до PE, автоматически не исправлен'),
      ('Метамодель установленной Archi','PASS','1096/1096 отношений разрешены; отклонений 0; подмен типов нет'),
      ('Загрузка / сохранение / повторная загрузка','PASS','Native Archi '+n['archiVersion']+' / jArchi '+n['jArchiVersion']),
      ('Идемпотентность','PASS','Повторный native запуск дал байт-в-байт идентичный файл'),
      ('Визуальный просмотр','PASS','Оба overview, изменённый участок EA-00 и все 18 фрагментов PE при масштабе 100%; отсутствующих SVG-подписей 0'),
      ('Испытания MVP, конкурентов, спроса, TCO','NOT RUN','Выполнены только концептуальные синтетические примеры; преимущество и рынок не доказаны'),
      ('Публикация модели','PASS','jArchi/ACLI, резервная копия, сверка исходного хеша, атомарная замена рабочей модели')]
    save(OUT/'validation-checklist.csv',csv_data([{'check':k,'status':s,'evidence':e} for k,s,e in checks]))
    table='\n'.join('| '+k+' | '+s+' | '+e+' |' for k,s,e in checks)
    save(ROOT/'reports/TASK-PR2-PE-validation.md',f'''# TASK-PR2-PE — валидация ProductExit v1.1

Дата: 2026-12-10. Рабочая модель опубликована через jArchi/ACLI. Применимые проверки изменений пройдены; общий исторический evidence-lint сохраняет замечания. GUI-жест и испытания продукта не заявляются выполненными.

| Проверка | Статус | Основание |
|---|---|---|
{table}

SHA-256 опубликованного файла: `{a['model_sha256']}`.

[acceptance.json](PR2-PE/acceptance.json), [native-result.json](PR2-PE/native-result.json), [structural-validation.json](PR2-PE/structural-validation.json), [view-contract-validation.json](PR2-PE/view-contract-validation.json), [visual-review.json](PR2-PE/visual-review.json), [package-checks.json](PR2-PE/package-checks.json), [publication.json](PR2-PE/publication.json).

Логи исходных примеров: [optimize_demo.log](PR2-PE/optimize_demo.log), [calendar_demo.log](PR2-PE/calendar_demo.log), [validate_package.log](PR2-PE/validate_package.log). Скрипты пакета запущены без изменения исходников с PYTHONUTF8=1: их Path.read_text() без явной кодировки иначе зависит от Windows CP1251. Проверка не эквивалентна промышленному оптимизатору или MVP.

Поля NOT RUN в логе validate_package.py и XML-валидаторе описывают пределы этих инструментов. Фактический native roundtrip/метамодель и визуальный просмотр подтверждены отдельными файлами выше. Физический двойной щелчок по ссылке не выполнялся. Для ручной проверки открыть models/sbertech.archimate в Archi, открыть EA-00, дважды щёлкнуть по карточке ProductExit рядом с ChangeTwin и по обратной ссылке EA-00. Не сохранять поверх файла старый экземпляр из ранее открытого GUI.
''')
    reuse=records(MAT/'reuse-actual.csv');comparison_table='\n'.join('| '+r['solution']+' | '+r['documented_scope']+' | '+r['proposed_pe_difference']+' | '+r['evidence_boundary']+' |' for r in compare)
    reuse_table='\n'.join('| '+r['prd']+' | '+r['name']+' | `'+r['archi_id']+'` | '+r['existing_status']+' |' for r in reuse)
    status=Counter(r['status'] for r in records(MAT/'relationships.csv'))
    report=f'''# TASK-PR2-PE — ProductExit v1.1

Дата: 2026-12-10. **Реализовано и опубликовано** в единой рабочей модели через jArchi/ACLI. Создано ровно одно комплексное представление «TO-BE. PR2-PE. ProductExit — оптимизация коммерческого портфеля». В EA-00 добавлена одна нативная ссылка рядом с ChangeTwin. Содержание ChangeTwin не изменено.

## Изменения модели

Рабочий файл: [models/sbertech.archimate](../models/sbertech.archimate). Было 841/889/150, стало **928 элементов, 1096 отношений, 151 вид**: +87 элементов, +207 отношений, +1 вид. Все прежние ID, семантика, представления и геометрия сохранены. Исключение по охвату — одна новая фигура View Reference и служебное свойство её идемпотентного поиска в EA-00; прежние фигуры не передвигались. Снимок до PE: [pr2-pe-before.archimate](../models/checkpoints/pr2-pe-before.archimate); исходный baseline сохранён. SHA-256 опубликованной модели: `{a['model_sha256']}`.

В актуальной модели не было ProductExit v1.0; миграция старых ID неприменима. Скрипт ищет собственные устойчивые PE-ID и переиспользует их при повторном запуске. Реестр baseline комплекта относится к доснимку до ChangeTwin; несовпадение хеша ожидаемо. Каждый из 14 UUID сверён с актуальным checkpoint после CT; подмена старой моделью не выполнялась.

Комплект был извлечён в корень репозитория и сохранён в [tasks/PR2-ProductExit](../tasks/PR2-ProductExit/TASK-PR2-PE.md). Перенесены только файлы PE; оставшиеся в корне материалы CT не смешаны с пакетом. Архив tasks/PR2-ChangeTwin, результаты TASK-007/008/CT и все 430 исследовательских PRD сохранены.

## Единственная схема

Пять полос: Motivation; бизнес-решение заказчика; приложение и функции; данные и экономика; AS-IS-переиспользование и конкуренция. Созданы отдельные **Product** (предлагаемое коммерческое предложение) и **Application Component** (его реализация), семь логических компонентов, семь функций, три прикладных сервиса, Capability, заинтересованные лица, Driver/Assessment/Value, бизнес-роли и процессы, данные и ограничения. Это проект P/TO-BE; неизвестное правообладание/использование существующих продуктов не уточнялось по догадке.

Шесть BR представлены Goal и не включены в число 26 системных требований. Все 26 — native Requirement с полным текстом v1.1, приёмкой, основанием, источником, оценками и трассировкой к BR/функциям/компонентам. Состав: 16 FR, 8 NFR, 2 IR; **18 Must / 7 Should / 1 Could**. Взвешенные оценки пересчитаны по `(25V+20K+20S+15I+10D+10U)/100`. Видимы обязательные восемь требований контракта и FR14 Should; остальные 17 доступны в дереве модели, свойствах и реестре. Дополнительных PE-видов нет.

Четыре механизма **Economic Dependency Graph, Avoidable Cost Engine, Portfolio Transition Optimizer, Benefit Verification Engine** показаны подписанными notes PE-M01–M04 с привязкой к согласованным C/F. Новых четырёх микросервисов или архитектурных сущностей не создано. Таблица [core-mechanisms.csv](PR2-PE/specification/core-mechanisms.csv) сохраняет связи с требованиями и критериями.

Процесс: снимок → допустимые сценарии → baseline и оптимизация → комитет → утверждённая версия → внешнее исполнение → факт платежей → следующий цикл. Контрольный вариант «сохранить всё», preserve/migrate/merge/exit, сохранение прежних условий на новой ИС, договорные запреты, лимиты и неизвестность показаны явно. PE не изменяет договоры, не выполняет транзакции и не отключает инфраструктуру. Роли и процессы относятся к предполагаемому заказчику, не к утверждённой организационной структуре СберТеха.

Цепочка Data Object означает записи экономической модели: когорта → договор → коммерческое предложение клиента → процесс → ИС → ресурс и все потребители → CostCommitment → календарь. Это не заявление о реальных клиентах или ресурсах СберТеха. На схеме разделены технический вывод, прекращение обязательства, распределение расходов, высвобождение мощности и подтверждённая экономия. Невозвратная предоплата не превращена в выгоду; пропуск срока отмены сохраняет следующий платёж.

## Примеры и финансовые допущения

Оба исходных скрипта выполнены, JSON совпали с expected-results. Первый: оптимум migrate/migrate/preserve_terms, поток 5 млн ₽/год, NPV 6,416126 млн. При неизвестной зависимости предпочтителен keep; переход 99% не освобождает общую зависимость. Отдельная понятная CFO иллюстрация двух тарифов и одной общей ИС подчёркивает необходимость совместного решения.

Календарный пример: уже оплаченная невозвратная лицензия 18 млн, продления в месяцах 13/25, уведомления до конца 10/22. Среди перечисленных дат оптимален месяц 10: NPV 9,347112 млн; месяц 11: −6,033593 млн. Это не доказательство глобального оптимума для иных дат или условий. Запрет договора, unknown и недостаточный бюджет исключают сценарий.

Бюджет поставщика 28,08 млн ₽, 6+2 месяца, лицензия 3–6 млн/год, качество и производительность — **проектные допущения и цели**. Не подтверждены спрос, готовность платить, масштабируемость, юридическая допустимость конкретных переходов и достигнутая экономия. Демо не являются MVP или испытанием конкурентов.

## Переиспользование и доказательность

Все 14 записей reuse-existing.csv проверены по UUID, имени, типу, property-ID и прежнему статусу. На схеме девять существующих объектов; остальные доступны в реестре без вымышленных связей. Новые интеграционные Association имеют H/TO-BE и описывают предполагаемое использование; не заявляют поток через подтверждённый API. Для System Software не изобретены сервисы ради допустимости линии. Все новые элементы P, отношения: {status['P']} P и {status['H']} H.

| PRD | Объект | UUID | Прежний статус |
|---|---|---|---|
{reuse_table}

Product Pricing/Dynamic Decisions использует один UUID; Product360 PRD-091 и компонентный аспект PRD-366 не объявлены отдельными коммерческими предложениями. Оба старых объекта Cost Calculator PRD-109 и SZUX PRD-350 сохранены; для PE показан основной PRD-109, не два продукта. Их sizing не выдан за TCO/NPV. Исходные соответствия и ограничения сохранены в [overlap-audit.csv](PR2-PE/overlap-audit.csv).

Общая база дополнена **36 источниками** (проектный комплект и 35 внешних записей) и **294 утверждениями**. Источники пакета S01–S35 получили глобальные PE-S01–PE-S35 с [crosswalk](PR2-PE/source-crosswalk.csv); старые S-* и история не перезаписаны. Общий объём: {pub['source_count']} источников, {pub['claim_count']} утверждений. Проектные элементы и отношения ссылаются на согласованный проектный источник `{SOURCE_ID}`; сравнение не повышает их статус до F.

## Конкурентное позиционирование

Все 17 сравнений и 35 источников сохранены. На схеме явно показаны обязательные российские конкуренты; внешние продукты остаются notes и не созданы как активы СберТеха. Таблица воспроизводит предоставленные описания; «не подтверждено» не означает отсутствия функции.

| Решение | Документированная область по комплекту | Предполагаемое отличие PE | Граница доказательности |
|---|---|---|---|
{comparison_table}

Дополнительно открыты страницы [Контур](https://iso.ru/ru/products/predict/), [Optimacros](https://optimacros.com/news/s-op/), [Unitarius](https://unitarius.ru/pricing), [Диасофт](https://www.diasoft.ru/about/news/22637/), [SILA Union](https://silaunion.ru/articles/arkhitektura-predpriyatiya-kak-vnedrit-vad-dlya-zashchity-it-investiciy-i-upravleniya) и [Naumen](https://blog.naumen.ru/financial-management-in-itam/). Это проверка публичных описаний, не независимое функциональное испытание. Dynamika не открылась через доступный инструмент: сохранено происхождение сведений из комплекта, повторная независимая проверка не заявляется. Остальные источники перенесены с исходными ограничениями; правовая экспертиза не выполнялась.

Гипотеза C — совместная оптимизация коммерческих решений, клиентских переходов, технологических зависимостей и фактически устранимых расходов с учётом сроков прекращения обязательств. Универсальная математическая оптимизация, NPV и российское происхождение сами по себе не новизна. **Контур/Optimacros и индивидуальная комбинация CPM+EA+ITAM+биллинг — сильнейшие альтернативы.** Предусмотрено сравнение одинаковой задачи по допустимому NPV, первичной настройке, повторному расчёту и TCO за три года; измеренных результатов пока нет. Если готовая модель PE не даёт преимущества — доработка имеющегося ПО или консалтинг. Отсутствие аналогов и превосходство не утверждаются.

## Навигация, индекс и проверки

В EA-00 ровно одна новая native View Reference рядом с CT; в PE — обратная ссылка. Всего 174 ссылки, 151/151 вид достижим, все прежние 150 сохранены, глубина ≤2. Проверен фактический XML-граф нативных ссылок. Физический двойной щелчок в GUI **NOT RUN** по сохраняющемуся указанию пользователя работать через jArchi/ACLI без управления ПК.

Индекс сохраняет 430 PRD и их прежнюю классификацию, обновляя только новые расположения и маршруты; ProductExit добавлен отдельной проектной записью, не как исследованный AS-IS продукт. [Локальный поиск](../exports/PR2-PE/search.html), [product-locator.csv](PR2-PE/product-locator.csv), [project-products.csv](PR2-PE/project-products.csv), [object-index.csv](PR2-PE/object-index.csv), [view-index.csv](PR2-PE/view-index.csv), [маршруты](PR2-PE/navigation-routes.csv).

Метамодель: 1096/1096 отношений разрешены установленной Archi; типы не подменялись. Native load/save/load выполнен. Повторный запуск байт-идентичен. Структура, ID, endpoints и новые evidence-метаданные пройдены; новых замечаний 0. Сохраняются 21 прежняя ошибка статусов и 284 предупреждения метаданных. Оба экспорта и все зоны PE просмотрены в общем виде и фрагментах 100%. Детали — [TASK-PR2-PE-validation.md](TASK-PR2-PE-validation.md).

## Файлы и воспроизводимость

[Галерея](../exports/PR2-PE/index.html), [ProductExit SVG](../exports/PR2-PE/PR2-PE.svg), [ProductExit PNG](../exports/PR2-PE/PR2-PE.png), [EA-00 SVG](../exports/PR2-PE/EA-00.svg), [EA-00 PNG](../exports/PR2-PE/EA-00.png). Реестры: [элементы](PR2-PE/specification/elements-native.csv), [отношения](PR2-PE/specification/relationships-native.csv), [требования](PR2-PE/specification/requirements-native.csv), [трассировка](PR2-PE/specification/traceability-native.csv), [сравнение](PR2-PE/comparison.csv), [проверки источников](PR2-PE/source-verification.csv).

```powershell
python scripts/pr2_pe_prepare.py
python scripts/pr2_pe_layout.py
python scripts/pr2_pe_build.py
python scripts/pr2_pe_build.py
python scripts/pr2_pe_accept.py
# Просмотреть оба native-экспорта; visual-review.json должен соответствовать хешу кандидата.
python scripts/pr2_pe_accept.py --publish
python scripts/pr2_pe_report.py
```

Скрипт подготовки запускает оба demos и validate_package.py с UTF-8. Запись — scripts/pr2_pe_model.ajs через установленный jArchi/ACLI. Кандидат .runtime/pr2-pe/model.archimate; публикация проверяет хеш, evidence-коллизии, приёмку и visual-review.json, сохраняет backup и атомарно заменяет рабочий файл. Отчёт проверяет хеш опубликованного файла, неизменность исходного baseline и всех прежних evidence-строк. AGENTS.md и ROADMAP.md актуализированы. Сторонние расширения не устанавливались, Git commit/push не выполнялись.

Работа остановлена после TASK-PR2-PE. Третий продукт и задание №3 не начаты.
'''
    save(ROOT/'reports/TASK-PR2-PE-report.md',report)
    page='''<!doctype html><meta charset="utf-8"><title>ProductExit v1.1 и EA-00</title><style>body{font:17px Segoe UI;margin:30px;max-width:1450px}img{width:100%;border:1px solid #ccc}section{margin:40px 0}</style><h1>ProductExit v1.1 · архитектура и навигация</h1><p>Одна комплексная схема ProductExit. ChangeTwin сохранён без изменений. Проектные показатели не являются результатами испытаний.</p><p><a href="search.html">Поиск по продуктам, объектам и видам</a> · <a href="../../reports/TASK-PR2-PE-report.md">Отчёт</a> · <a href="../../reports/TASK-PR2-PE-validation.md">Валидация</a> · <a href="../../models/sbertech.archimate">Модель Archi</a></p>'''
    for name,title in [('PR2-PE','ProductExit — оптимизация коммерческого портфеля'),('EA-00','Единая архитектурная карта')]:
        page+='<section><h2>'+title+'</h2><p><a href="'+name+'.svg">SVG</a> · <a href="'+name+'.png">PNG, полный размер</a></p><a href="'+name+'.svg"><img src="'+name+'.png" alt="'+title+'"></a></section>'
    save(ROOT/'exports/PR2-PE/index.html',page)
    print('Reports saved; published hash, baseline and historical evidence verified.')

if __name__=='__main__':main()
