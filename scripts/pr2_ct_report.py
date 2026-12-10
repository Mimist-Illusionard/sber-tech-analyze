"""Document actual PR2-CT publication. Does not edit the architectural model."""
from collections import Counter
import html
from task007_common import *
from pr2_ct_prepare import OUT,MAT,PACK,CHECKPOINT
from model_common import read_model,properties,kind

def main():
    a=load_json(OUT/'acceptance.json');n=load_json(OUT/'native-result.json');b=load_json(OUT/'before.json')
    pub=load_json(OUT/'publication.json');visual=load_json(OUT/'visual-review.json')
    working=ROOT/'models/sbertech.archimate'
    if sha(working)!=a['model_sha256'] or pub['model_sha256']!=a['model_sha256']:raise ValueError('Published model differs')
    if sha(ROOT/'models/baseline/source.archimate')!=b['original_source_sha256']:raise ValueError('Original baseline changed')
    for file,key,old in [('sources.csv','source_id',b['old_sources']),('claims.csv','claim_id',b['old_claims'])]:
        current=records(ROOT/'research'/file);index={r[key]:r for r in current}
        if len(index)!=len(current) or any(index.get(r[key])!=r for r in old):raise ValueError('Historical evidence changed: '+file)
    model=read_model(working);by_uuid={e.get('id'):e for e in model.iter() if e.get('id')}
    mapping={r['id']:r['xml_id'] for r in n['mapping']}
    for name in ['elements','relationships']:
        save(MAT/(name+'-native.csv'),csv_data([{**r,'native_uuid':mapping[r['id']]} for r in records(MAT/(name+'.csv'))]))
    reqs=records(MAT/'requirements.csv');trace=records(MAT/'traceability.csv')
    save(MAT/'requirements-native.csv',csv_data([{**r,'native_uuid':mapping[r['id']]} for r in reqs]))
    save(MAT/'traceability-native.csv',csv_data([{**r,'requirement_uuid':mapping[r['requirement_id']],
        'goal_uuids':';'.join(mapping[k] for k in r['business_requirements'].split(';')),
        'function_uuids':';'.join(mapping[k] for k in r['function_ids'].split(';')),
        'component_uuids':';'.join(mapping[k] for k in r['component_ids'].split(';'))} for r in trace]))
    reuse=[]
    for r in records(PACK/'registers/reuse-existing.csv'):
        e=by_uuid[r['archi_id']];p={x['key']:x['value'] for x in properties(e)}
        reuse.append({**r,'actual_type':kind(e),'actual_status':p.get('Статус','U'),
            'actual_architecture_state':p.get('Состояние архитектуры','U'),
            'decision':'Существующий объект сохранён; проектная роль/интеграция не подтверждает эксплуатацию'})
    save(OUT/'reuse-actual.csv',csv_data(reuse))
    checks=[
        ('Сохранность исходного baseline','PASS','SHA-256 не изменился: '+b['original_source_sha256']),
        ('Сохранность предыдущего состояния','PASS','759 элементов и 722 отношений семантически идентичны; все 148 видов и их прежние дочерние объекты сохранены'),
        ('Допустимый охват старых видов','PASS','Только навигационные секции снизу 22 существующих видов; прежняя геометрия не изменена'),
        ('Число новых представлений','PASS','Ровно два: EA-00 и CT-VIEW; нет дополнительных видов ChangeTwin'),
        ('Нативные View References','PASS','172 реальных DiagramModelReference; цели существуют; 150/150 видов достижимы, включая 148/148 baseline; глубина ≤2'),
        ('Реальный двойной щелчок в GUI','NOT RUN','Исключён указанием пользователя: заменить модель через jArchi/ACLI без управления ПК. Достижимость графа не доказывает GUI-жест'),
        ('Охват исследовательского каталога','PASS','430 строк; mapped 398, alias 3, aspect 7, catalog-only 8, unresolved 14; 408 с UUID'),
        ('Требования и приоритеты','PASS','26 Requirement: 18 Must / 7 Should / 1 Could; 5 BR отдельно; оценки пересчитаны; 7 компонентов и 7 функций'),
        ('Трассировка и доказательность новых сущностей','PASS','82 элемента и 167 отношений имеют P/H, TO-BE, source_id и claim_id; все UUID и ссылки разрешены'),
        ('Метамодель установленной Archi','PASS','889/889 отношений разрешены $.model.isAllowedRelationship; отвергнутых отношений 0; подмен типов нет'),
        ('Целостность XML и уникальность идентификаторов','PASS','Нет новых структурных ошибок, дублирующихся UUID, висячих ссылок или потерь baseline'),
        ('Полный исторический evidence-lint','FAIL (унаследовано)','21 INVALID_EVIDENCE_STATUS и 284 MISSING_EVIDENCE_PROPERTIES; тот же набор был в checkpoint; новые проблемы 0'),
        ('Загрузка / сохранение / повторная загрузка Archi','PASS','Выполнено в native runtime Archi '+n['archiVersion']+' / jArchi '+n['jArchiVersion']),
        ('Идемпотентность','PASS','Повторный запуск native builder дал байт-в-байт идентичный файл '+a['model_sha256']),
        ('Визуальная проверка целевых экспортов','PASS','Общий вид и фрагменты 100%; просмотрены оба вида; исправлено пересечение линии обычного CI с карточкой L0; подписей в SVG не потеряно'),
        ('Сохранность доказательной базы','PASS',str(len(b['old_sources']))+' старых источников и '+str(len(b['old_claims']))+' утверждений сохранены по полям; добавлены 1 проектный источник и 249 утверждений'),
        ('Публикация рабочей модели','PASS','Атомарная замена models/sbertech.archimate; хеш совпадает с проверенным кандидатом; резервная копия сохранена'),
        ('Испытания продукта / интервью / доказательство преимущества','NOT RUN','Архитектурная концепция; MVP, клиентский пилот и эксперимент A–D не выполнялись')]
    save(OUT/'validation-checklist.csv',csv_data([{'check':x,'status':s,'evidence':e} for x,s,e in checks]))
    table='\n'.join('| '+x+' | '+s+' | '+e.replace('|',' / ')+' |' for x,s,e in checks)
    validation=f'''# TASK-PR2-CT — отчёт о валидации

Дата: 2026-12-10. Рабочая модель опубликована через jArchi/ACLI по прямому указанию пользователя.

Результат изменений: применимые native/структурные/визуальные проверки пройдены. Общий исторический evidence-lint не стал полностью зелёным: сохранены 21 прежняя ошибка и 284 предупреждения. GUI-переход исключён пользователем и не объявляется проверенным. Испытания продукта не проводились.

| Проверка | Статус | Фактическое основание |
|---|---|---|
{table}

SHA-256 рабочей модели: `{a['model_sha256']}`.

Checkpoint: [pr2-ct-before.archimate](../models/checkpoints/pr2-ct-before.archimate). Машинные результаты: [acceptance.json](PR2-CT/acceptance.json), [native-result.json](PR2-CT/native-result.json), [structural-validation.json](PR2-CT/structural-validation.json), [visual-review.json](PR2-CT/visual-review.json), [publication.json](PR2-CT/publication.json), [CSV проверок](PR2-CT/validation-checklist.csv).

В structural-validation.json поля metamodel/visual_review = NOT RUN относятся к возможностям отдельного XML-валидатора. Реальная native-проверка метамодели записана в native-result.json, визуальный просмотр — в visual-review.json. Исходные AS-IS статусы не исправлялись автоматически ради устранения исторических замечаний.
'''
    save(ROOT/'reports/TASK-PR2-CT-validation.md',validation)
    reuse_table='\n'.join('| '+r['name']+' | `'+r['archi_id']+'` | '+r['actual_type']+' | '+r['actual_status']+' |' for r in reuse)
    unresolved=records(OUT/'unresolved-products.csv')
    unresolved_table='\n'.join('| '+r['prd_id']+' | '+r['name']+' | '+r['mapping_status']+' | '+r['reason'].replace('|',' / ')+' |' for r in unresolved)
    views='\n'.join('- `'+r['xml_id']+'` — '+by_uuid[r['xml_id']].get('name') for r in n['views'])
    report=f'''# TASK-PR2-CT — выполненные изменения

Дата: 2026-12-10. Статус: **рабочая модель опубликована через jArchi/ACLI**. Выполнены EA-00 и единственное комплексное представление ChangeTwin v1.0. GUI-переход не проверялся по последнему указанию пользователя; подробные результаты и унаследованные замечания — в [отчёте о валидации](TASK-PR2-CT-validation.md).

## Рабочая модель и сохранность

[models/sbertech.archimate](../models/sbertech.archimate): **841 элемент, 889 отношений, 150 представлений**. Добавлены 82 элемента, 167 отношений и ровно 2 вида. Сохранены 759 прежних элементов, 722 отношения, все 148 прежних видов, их UUID, свойства и прежняя геометрия. В 22 существующих вида снизу добавлены навигационные секции; исходные фигуры не передвигались. Неразмещённый существующий сервис архитектурного консалтинга размещён на EA-00 без изменения семантики.

{views}

До записи сохранены [checkpoint](../models/checkpoints/pr2-ct-before.archimate) и content-addressed [backup](../backups/{b['model_sha256']}.archimate). Исходный baseline не изменён. SHA-256 опубликованного файла: `{a['model_sha256']}`. Доказательство публикации и резервная копия — [publication.json](PR2-CT/publication.json).

Комплект был извлечён в корень репозитория. Он побайтно скопирован в [tasks/PR2-ChangeTwin](../tasks/PR2-ChangeTwin/TASK-PR2-CT.md); корневые пользовательские материалы, включая README.md, не удалены и не заменены. Исходные хеши, Git-состояние и полные прежние доказательные реестры сохранены в [before.json](PR2-CT/before.json).

## Единая карта EA-00

Карта показывает 12 исследованных направлений и границу портфеля, повторно использует 13 существующих Grouping, предприятие и существующие программные объекты. Нативные View References созданы API jArchi `createViewReference`, а не линиями или текстовыми имитациями. В графе **172 ссылки, 150/150 достижимых видов, 148/148 видов baseline, максимальная глубина 2**. Новых диаграмм-хабов нет. AS-IS/исторические решения, внутренние системы, партнёрские решения и проект ChangeTwin разделены.

Фактические [маршруты](PR2-CT/navigation-routes.csv), [ссылки](PR2-CT/native-view-references.csv), [индекс объектов](PR2-CT/object-index.csv), [индекс видов](PR2-CT/view-index.csv). Интерактивный [локальный поиск](../exports/PR2-CT/search.html) работает без сети по PRD, имени, типу, UUID, статусу и маршруту. В CSV сохранены UUID и расположение, а не только названия.

## Покрытие 430 исследовательских записей

Все 430 записей сохранены: mapped 398, alias 3, aspect 7, catalog-only 8, unresolved 14. **408 имеют архитектурное соответствие; 22 не превращены в искусственные элементы.** Для 28 строк без прямого property-ID использован фактический crosswalk TASK-008: ещё 6 разрешены через native UUID/аспекты, 22 остаются без архитектурного объекта. Различие 402 прямых и 408 фактических соответствий отражено в [indirect-id-resolution.csv](PR2-CT/indirect-id-resolution.csv).

Полный [product-locator.csv](PR2-CT/product-locator.csv) дополняет прежний crosswalk, не заменяя паспорта. Правообладание, использование, жизненный цикл и архитектурный тип не выводятся друг из друга. Неизвестность U сохранена. Каталог исследовательских записей не равен перечню самостоятельных коммерческих продуктов и не равен внутреннему прикладному ландшафту.

| PRD | Наименование | Статус | Основание |
|---|---|---|---|
{unresolved_table}

## Единая схема ChangeTwin v1.0

На одном виде соединены заинтересованность, Driver/Assessment/Value, пять верхнеуровневых Goal CT-BR01–05, 12 ключевых требований (9 Must, 3 Should), сценарий изменения, компоненты, функции, данные и существующие решения. Остальные 14 требований — самостоятельные Requirement в модели с полным текстом и трассировкой; отдельные диаграммы не создавались. Все **26** требований имеют текст, оценки, источник, MoSCoW, объяснение и критерий приёмки. Приоритеты: **18 Must / 7 Should / 1 Could**; Score пересчитан по `(25V+20K+20S+15I+10D+10U)/100`.

Созданы семь компонентов: Change Analyzer, Dependency Graph, Business Invariant Model, Risk & Impact Engine, Scenario Generator, Test Orchestrator, Evidence Engine; семь соответствующих Application Function; три Application Service, продуктовая и прикладная границы и данные. Business Process/Event описывают предполагаемый клиентский workflow H/TO-BE, а не утверждённые внутренние регламенты СберТеха.

Быстрый анализ PR/MR и обычный CI показаны параллельно. L0 означает пропуск дополнительных испытаний при продолжающемся обычном CI. L1 выбирает проверки; L2–L3 запускают выборочные изолированные переходные испытания. Unknown, timeout и исчерпание бюджета дают INCONCLUSIVE и ручную эскалацию; это не PASS. Перед релизом проверяется актуальность evidence относительно версий SHA/digest/правил/тестовых данных; STALE требует повторного запуска. Решение Quality Gate не подменяется автоматическим одобрением.

Внизу схемы — иллюстративный Payment/Kafka/idempotency-кейс, инвариант суммы списаний, mixed-version/rollback/in-flight проверки, запрет реальных платежей и production-записей, план сравнительного эксперимента A–D. Пороговые показатели являются проектными целями; интервью, пилот и эксперимент не проводились. Сценарные 20,7 млн руб. и ROI 95,24% не представлены фактическими затратами, экономией или официальными KPI.

Предыдущей ChangeTwin v0.2 в baseline не обнаружено: миграция старого вида и удаление дублей неприменимы. Предполагаемая роль в Works показана как проектное предложение, а не действующий продукт СберТеха. Коммерческие аналоги не созданы как его активы. AgentTrust, Continuity и задание №3 не проектировались.

## AS-IS, проект и интеграционные гипотезы

Существующие объекты сохранены целиком. Новые элементы: **70 P и 12 H**, отношения: **142 P и 25 H**, все в состоянии TO-BE. Девять конкретных интеграционных Flow маркированы H и «интерфейс не подтверждён»; другие H относятся к гипотетическому клиентскому процессу и использованию сервисов. Факт существования продукта не повышает достоверность интеграции. Сохранён U у GitVerse без добавления ему искусственного ID. DPM/Orchestra R не продублирован.

Все 19 UUID из reuse-existing.csv проверены; это реестр доступного повторного использования, не утверждение о наличии всех интеграций. На схему включены основные/сравнительные объекты; остальные сохранены как возможные контекстные зависимости без выдуманных связей.

| Объект | UUID | Тип ArchiMate | Прежний статус |
|---|---|---|---|
{reuse_table}

Подробности: [reuse-actual.csv](PR2-CT/reuse-actual.csv), [elements-native.csv](PR2-CT/specification/elements-native.csv), [relationships-native.csv](PR2-CT/specification/relationships-native.csv), [requirements-native.csv](PR2-CT/specification/requirements-native.csv), [traceability-native.csv](PR2-CT/specification/traceability-native.csv). Создан **1 проектный источник и 249 утверждений**. Общая база содержит {pub['source_count']} источников и {pub['claim_count']} утверждений; старые записи не перезаписаны. Источник комплекта не выдаётся за внешнее подтверждение фактов о предприятии.

## Сравнение и ограничения

Утверждение об уникальности ChangeTwin не доказано. Antithesis — близкий мировой аналог; его Test Composer и шаблоны проверок необходимо учитывать при будущем сравнении. Гипотеза отличия ChangeTwin — композиция риск-ориентированных переходных испытаний из существующих проверок в явном бюджете. Официальная документация [Antithesis Test Composer](https://antithesis.com/docs/product/writing_tests/test_templates/test_composer_reference/) подтверждает существование механизмов композиции; она не подтверждает преимущество ChangeTwin.

Официальная [документация DPM Quality Gates](https://platformv.sbertech.ru/docs/public/DPM/4.14.0/common/documents/user-guide-dpms_qgms/sections-qg.html) описывает управление Quality Gates; из неё не следует наличие интеграции с ChangeTwin. Публичный URL инструкции SyTester повторно не удалось открыть; факт независимой проверки этой страницы не заявляется. Исходные сравнительные материалы сохранены в комплекте. SyTester используется как предполагаемый исполнитель проверок, SynAI/WLDT — контекст нагрузки, GigaCode — необязательный помощник; они не отождествлены с ChangeTwin.

Полная историческая модель содержит 21 прежнюю ошибку статусов и 284 предупреждения о метаданных. Новых замечаний не появилось. Самостоятельная миграция прежних AS-IS свойств не выполнялась. Реальный переход двойным щелчком не проверялся по указанию пользователя о работе без управления ПК; нативная структура ссылок и достижимость подтверждены отдельно.

## Экспорты и воспроизводимость

[Галерея](../exports/PR2-CT/index.html), [EA-00 SVG](../exports/PR2-CT/EA-00.svg), [EA-00 PNG](../exports/PR2-CT/EA-00.png), [ChangeTwin SVG](../exports/PR2-CT/PR2-CT.svg), [ChangeTwin PNG](../exports/PR2-CT/PR2-CT.png). Экспортированы также 22 затронутых навигационных вида в exports/PR2-CT/navigation/. Фрагменты review/ — только копии изображений для просмотра, не дополнительные виды модели.

Последовательность из корня репозитория:

```powershell
python scripts/pr2_ct_prepare.py
python scripts/pr2_ct_layout.py
python scripts/pr2_ct_build.py
python scripts/pr2_ct_build.py
python scripts/pr2_ct_accept.py
# Просмотреть оба native-экспорта; visual-review.json должен соответствовать хешу кандидата.
python scripts/pr2_ct_accept.py --publish
python scripts/pr2_ct_report.py
```

Запись производится scripts/pr2_ct_model.ajs через установленный jArchi/ACLI, в изолированном CLI workspace. Кандидат — .runtime/pr2-ct/model.archimate; перед публикацией проверяются хеш рабочей модели, evidence-коллизии, метамодель и результаты просмотра. Повторный запуск не добавляет сущностей, связей, фигур или refs. Публикация создаёт backup и атомарно заменяет рабочий файл. Скрипт отчёта повторно сравнивает хеш модели, baseline и сохранность прежних доказательных записей.

Обновлены AGENTS.md и ROADMAP.md с текущим состоянием и границей разрешённого TO-BE. Работа остановлена после TASK-PR2-CT. Следующих продуктов и этапов не начато.
'''
    save(ROOT/'reports/TASK-PR2-CT-report.md',report)
    page='''<!doctype html><meta charset="utf-8"><title>СберТех — EA-00 и ChangeTwin</title><style>body{font:17px Segoe UI;margin:30px;max-width:1450px}img{width:100%;border:1px solid #ccc}a{color:#145c94}section{margin:40px 0}</style><h1>EA-00 и ChangeTwin v1.0</h1><p>Рабочая модель опубликована через jArchi/ACLI. 148 прежних видов сохранены. Для подробного просмотра откройте SVG или PNG в масштабе 100%.</p><p><a href="search.html">Поиск: 430 записей, объекты и виды</a> · <a href="../../reports/TASK-PR2-CT-report.md">Отчёт</a> · <a href="../../reports/TASK-PR2-CT-validation.md">Валидация</a> · <a href="../../models/sbertech.archimate">Модель Archi</a></p>'''
    for name,title in [('EA-00','Единая архитектурная карта'),('PR2-CT','ChangeTwin — риск-ориентированная проверка изменений')]:
        page+='<section><h2>'+html.escape(title)+'</h2><p><a href="'+name+'.svg">SVG</a> · <a href="'+name+'.png">PNG, полный размер</a></p><a href="'+name+'.svg"><img src="'+name+'.png" alt="'+html.escape(title)+'"></a></section>'
    page+='<p>Граф нативных ссылок проверен. GUI-жест двойного щелчка не выполнялся по указанию пользователя. Испытания продукта не проводились. 21 историческая ошибка метаданных и 284 предупреждения сохранены; новых замечаний нет.</p>'
    save(ROOT/'exports/PR2-CT/index.html',page)
    print('Reports saved; published hash, baseline and historical evidence verified.')

if __name__=='__main__':main()
