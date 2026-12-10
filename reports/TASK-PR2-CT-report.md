# TASK-PR2-CT — выполненные изменения

Дата: 2026-12-10. Статус: **рабочая модель опубликована через jArchi/ACLI**. Выполнены EA-00 и единственное комплексное представление ChangeTwin v1.0. GUI-переход не проверялся по последнему указанию пользователя; подробные результаты и унаследованные замечания — в [отчёте о валидации](TASK-PR2-CT-validation.md).

## Рабочая модель и сохранность

[models/sbertech.archimate](../models/sbertech.archimate): **841 элемент, 889 отношений, 150 представлений**. Добавлены 82 элемента, 167 отношений и ровно 2 вида. Сохранены 759 прежних элементов, 722 отношения, все 148 прежних видов, их UUID, свойства и прежняя геометрия. В 22 существующих вида снизу добавлены навигационные секции; исходные фигуры не передвигались. Неразмещённый существующий сервис архитектурного консалтинга размещён на EA-00 без изменения семантики.

- `id-4fefff53ab0c4475b527787b33f243fc` — EA-00. Единая архитектурная карта СберТеха
- `id-e59a3363bef84ab286cf683f32474bee` — TO-BE. PR2-CT. ChangeTwin — риск-ориентированная проверка изменений

До записи сохранены [checkpoint](../models/checkpoints/pr2-ct-before.archimate) и content-addressed [backup](../backups/231109d5eb6bacc9c55674547389f800910a8a934d6e3553be5cdd7ed5fb87e9.archimate). Исходный baseline не изменён. SHA-256 опубликованного файла: `aa908ded029638148d8536c96442ee40673a4fbc19a0128db28d0e65920bfd02`. Доказательство публикации и резервная копия — [publication.json](PR2-CT/publication.json).

Комплект был извлечён в корень репозитория. Он побайтно скопирован в [tasks/PR2-ChangeTwin](../tasks/PR2-ChangeTwin/TASK-PR2-CT.md); корневые пользовательские материалы, включая README.md, не удалены и не заменены. Исходные хеши, Git-состояние и полные прежние доказательные реестры сохранены в [before.json](PR2-CT/before.json).

## Единая карта EA-00

Карта показывает 12 исследованных направлений и границу портфеля, повторно использует 13 существующих Grouping, предприятие и существующие программные объекты. Нативные View References созданы API jArchi `createViewReference`, а не линиями или текстовыми имитациями. В графе **172 ссылки, 150/150 достижимых видов, 148/148 видов baseline, максимальная глубина 2**. Новых диаграмм-хабов нет. AS-IS/исторические решения, внутренние системы, партнёрские решения и проект ChangeTwin разделены.

Фактические [маршруты](PR2-CT/navigation-routes.csv), [ссылки](PR2-CT/native-view-references.csv), [индекс объектов](PR2-CT/object-index.csv), [индекс видов](PR2-CT/view-index.csv). Интерактивный [локальный поиск](../exports/PR2-CT/search.html) работает без сети по PRD, имени, типу, UUID, статусу и маршруту. В CSV сохранены UUID и расположение, а не только названия.

## Покрытие 430 исследовательских записей

Все 430 записей сохранены: mapped 398, alias 3, aspect 7, catalog-only 8, unresolved 14. **408 имеют архитектурное соответствие; 22 не превращены в искусственные элементы.** Для 28 строк без прямого property-ID использован фактический crosswalk TASK-008: ещё 6 разрешены через native UUID/аспекты, 22 остаются без архитектурного объекта. Различие 402 прямых и 408 фактических соответствий отражено в [indirect-id-resolution.csv](PR2-CT/indirect-id-resolution.csv).

Полный [product-locator.csv](PR2-CT/product-locator.csv) дополняет прежний crosswalk, не заменяя паспорта. Правообладание, использование, жизненный цикл и архитектурный тип не выводятся друг из друга. Неизвестность U сохранена. Каталог исследовательских записей не равен перечню самостоятельных коммерческих продуктов и не равен внутреннему прикладному ландшафту.

| PRD | Наименование | Статус | Основание |
|---|---|---|---|
| PRD-007 | Kubernetes | unresolved | Каталожное Kubernetes не разграничено с DropApp и внешним Kubernetes; внешний движок уже существует в модели. |
| PRD-025 | Multi Data Clusters | unresolved | В исходном каталоге назначение Multi Data Clusters требует уточнения; границы с Data Tools не установлены. |
| PRD-068 | Works::API Mock & Contract Testing | unresolved | Не разрешена идентичность API Mock & Contract Testing / TestAPI; новый самостоятельный компонент не доказан. |
| PRD-083 | Frontend High Load | unresolved | Frontend High Load: название есть, но самостоятельный программный аспект и границы не установлены. |
| PRD-084 | Frontend Std | unresolved | Frontend Std: название/исторические компоненты известны; состав самостоятельной реализации не установлен. |
| PRD-085 | Backend | unresolved | Backend: слишком общее название; не доказано разграничение с существующими прикладными компонентами. |
| PRD-087 | Workflow | unresolved | Workflow / UI Workflow: соответствие имени и конкретной поставки не установлено. |
| PRD-095 | Document Generation | unresolved | Document Generation / Print: не разрешено тождество именованной поставки; технический DCGN учитывается отдельно. |
| PRD-111 | Application Configuration Manager | unresolved | Application Configuration Manager / Configuration: идентичность CFG и поставок не установлена. |
| PRD-142 | Platform V IAM | unresolved | Platform V IAM / IAM SE: не создавать второй программный объект до разграничения поставок. |
| PRD-159 | Business Applications: мастер-данные | unresolved | Business Applications: мастер-данные — ненормализованное функциональное наименование, границы неизвестны. |
| PRD-160 | Business Applications: продуктовый каталог | unresolved | Business Applications: продуктовый каталог — не установлена самостоятельная система и пересечение с Product360. |
| PRD-161 | Business Applications: поиск | unresolved | Business Applications: поиск — не установлено отличие от существующих Search/Index Search. |
| PRD-162 | Project Capacity Policy (PCP) | unresolved | PCP — механизм управления ресурсами; отдельное ПО/поведение/политика с определённым исполнителем не установлены. |
| PRD-188 | STOR | catalog-only | Нет документированного F-основания в существующем реестре утверждений; не создавать факт из предположения. |
| PRD-189 | ScanWork | catalog-only | Нет документированного F-основания в существующем реестре утверждений; не создавать факт из предположения. |
| PRD-409 | ИИ-помощник Data Tracker | catalog-only | Анонс функции Data Tracker не доказывает её работающую реализацию; не переводить анонс в действующий AS-IS. |
| PRD-414 | Jazz Вебинар | catalog-only | Jazz Вебинар: название предложения не устанавливает отдельный runtime или проверенный комплект услуг. |
| PRD-415 | Jazz XR | catalog-only | Jazz XR: название/исторические сведения не устанавливают отдельную актуальную программную реализацию. |
| PRD-420 | Внутренняя система сбора кадровых данных | catalog-only | Неименованная кадровая ИС из кейса: самостоятельная идентичность и границы не установлены. |
| PRD-427 | Корпоративная платформа обучения Сбера | catalog-only | Неименованная групповая платформа обучения: не установлены система, оператор и границы юридического лица. |
| PRD-429 | Технологическая платформа Platform V — запись №10975 | catalog-only | Юридическая запись Platform V №10975 относится по зеркалу к Сбербанку; не отдельный доказанный технический объект СберТеха. |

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
| GitVerse | `id-7c0805a703845a069db4caf7292633fe` | ApplicationComponent | U |
| Works::CodeScanner | `id-b07809d1c73a46e5925db18b0477e3a5` | ApplicationComponent | I |
| Works::Architect | `id-c3efc61e1e36436bbcb6787d6c38efd5` | ApplicationComponent | I |
| Works::Architect Hub | `id-ab7eabdccd7c4b1c83e79873c244f05d` | ApplicationComponent | I |
| Test Data Management | `id-e2400e638ecb41bb8d96e51b3bd00dc9` | ApplicationComponent | I |
| Overload | `id-069677d082ae41c495038de619bd03b4` | ApplicationComponent | I |
| Works::TestCulture | `id-e481709c191e48058473fa3d9e7fb238` | ApplicationComponent | I |
| Works::TestAPI | `id-692bb5a8ab4c47dea38c2c7e370fe6fa` | ApplicationComponent | I |
| DevOps Pipeline Management | `id-18be33cf4cd64d4cbf99069e5d0b486b` | ApplicationComponent | I |
| GigaCode | `id-0b3e926bf8004a498bd10967f4fd70f2` | ApplicationComponent | I |
| Flow | `id-408b2820893a4edf8b2e992eee84492f` | ApplicationComponent | I |
| Monitor | `id-63bf42d53ad0402fbfaad23b1e360d38` | ApplicationComponent | I |
| Works::Autotest | `id-200e5c5c0ff1429883a4fc27c571d766` | ApplicationComponent | I |
| Pangolin DB | `id-ade35a9bf5b04a978368db413d099d92` | SystemSoftware | I |
| Synapse Service Mesh | `id-e1ca46e2f5dc49f1b77ca22bbfb50ced` | SystemSoftware | I |
| Synapse Event Mesh | `id-c8c7bfee5a4f4f80925e875d1e10768c` | SystemSoftware | I |
| SynAI | `id-6ea8263dbad94985adf2084b41f43031` | SystemSoftware | I |
| SyTester (SYTE) | `id-40299730038c4bd29c37bd2104cecb14` | SystemSoftware | I |
| Workload Digital Twin (WLDT) | `id-7aa762c145b3454691935d699ab119fe` | SystemSoftware | I |

Подробности: [reuse-actual.csv](PR2-CT/reuse-actual.csv), [elements-native.csv](PR2-CT/specification/elements-native.csv), [relationships-native.csv](PR2-CT/specification/relationships-native.csv), [requirements-native.csv](PR2-CT/specification/requirements-native.csv), [traceability-native.csv](PR2-CT/specification/traceability-native.csv). Создан **1 проектный источник и 249 утверждений**. Общая база содержит 693 источников и 3874 утверждений; старые записи не перезаписаны. Источник комплекта не выдаётся за внешнее подтверждение фактов о предприятии.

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
