# Продуктовый ландшафт СберТеха — TASK-007

AS-IS: 2026-12-09. **430 исследовательских записей, не 430 коммерческих продуктов.** Состояние исследования: **partial**, complete-паспортов: 0.

Первый проход TASK-006 сохранён; все десять пакетов TASK-007 учтены по порядку. 179 паспортов дополнены, 251 новая запись остаётся registry_only_pending_identity_check. Все 601 исходная сравнительная карточка сохранены побайтно в provenance/task-007/.

- [Каталог CSV](products.csv) и [JSON](catalog.json).
- [Покрытие и классификация I](comparison-coverage.csv), [очередь](research-queue.csv).
- [Идентичности](identity-questions.csv), [пересечения](overlap-questions.csv), [совпадения имён H](name-overlaps.csv).
- [Связи](product-links.csv): исследовательские, не ArchiMate.
- [Crosswalk источников](source-crosswalk.csv), [группы URL](source-url-groups.csv).
- [Лицензии](licenses.csv), [права и дистрибуция](rights-and-distribution.csv), [реестр 94 записей](registry-crosswalk.csv).
- [Исходные строки всех CSV](history/), [собственные проверки](../../research/task-007/source-verification.csv).
- [Подробный отчёт](../../TASK-007-report.md).

Разработчик, продавец и правообладатель различаются. F в предоставленном материале может означать содержание вендорского сообщения/фрагмента, а не независимый тест. P здесь — критерий проверки существующей системы. Неизвестные функции, цены, SLA и TCO не заменяются нулём или утверждением об отсутствии. Архитектурная модель не изменена; Gap Analysis, проектирование и TASK-008 не выполняются.

Для новых блоков S-ID нормализованы по согласованному crosswalk. Исходные карточки содержат оригинальные S-ID из пространства имён TASK-007; не разрешайте их через старый sources.csv без crosswalk. 22 коллизии разрешены по явному решению пользователя.

## Указатель паспортов

| ID | Название | Исходный вид | Группа I | Версии карточек |
|---|---|---|---|---:|
| [PRD-001](passports/PRD-001.md) | DropApp | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-002](passports/PRD-002.md) | SberLinux OS | семейство | family | 2 |
| [PRD-003](passports/PRD-003.md) | SberLinux OS Server | продукт/редакция | edition_or_client | 2 |
| [PRD-004](passports/PRD-004.md) | SberLinux OS Core | продукт/редакция | edition_or_client | 2 |
| [PRD-005](passports/PRD-005.md) | Stack | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-006](passports/PRD-006.md) | S-UP | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-007](passports/PRD-007.md) | Kubernetes | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 2 |
| [PRD-008](passports/PRD-008.md) | EVOLUTION | совместный комплекс | product_or_offer_candidate | 2 |
| [PRD-009](passports/PRD-009.md) | Failover | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-010](passports/PRD-010.md) | Pangolin DB | продукт-кандидат | product_or_offer_candidate | 3 |
| [PRD-011](passports/PRD-011.md) | Kintsugi | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-012](passports/PRD-012.md) | GraDeLy | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-013](passports/PRD-013.md) | DataGrid | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-014](passports/PRD-014.md) | Grid Center | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-015](passports/PRD-015.md) | OLAP Analytics | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-016](passports/PRD-016.md) | CopyWala | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-017](passports/PRD-017.md) | Distributed DB | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-018](passports/PRD-018.md) | Ocean DB | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 2 |
| [PRD-019](passports/PRD-019.md) | О.К.Е.А.Н. | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 2 |
| [PRD-020](passports/PRD-020.md) | Vector DB | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-021](passports/PRD-021.md) | DataMarts | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-022](passports/PRD-022.md) | Radish | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-023](passports/PRD-023.md) | Search | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-024](passports/PRD-024.md) | Archiving | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-025](passports/PRD-025.md) | Multi Data Clusters | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-026](passports/PRD-026.md) | Application Sharding | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-027](passports/PRD-027.md) | Persistence | библиотека/набор | library_or_package | 2 |
| [PRD-028](passports/PRD-028.md) | Index Search | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-029](passports/PRD-029.md) | Synapse | семейство | family | 2 |
| [PRD-030](passports/PRD-030.md) | Synapse App Mesh | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-031](passports/PRD-031.md) | Synapse API Mesh | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-032](passports/PRD-032.md) | Synapse Service Mesh | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-033](passports/PRD-033.md) | Synapse Event Mesh | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-034](passports/PRD-034.md) | Synapse Messaging | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-035](passports/PRD-035.md) | Synapse Event-domain management | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-036](passports/PRD-036.md) | Synapse Event Transfer Service | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-037](passports/PRD-037.md) | Synapse Streaming Event Processing | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-038](passports/PRD-038.md) | Synapse File Exchange | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-039](passports/PRD-039.md) | Synapse Enterprise Integration | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-040](passports/PRD-040.md) | Synapse Event replication | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-041](passports/PRD-041.md) | Synapse Communications Transport | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-042](passports/PRD-042.md) | Corax | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-043](passports/PRD-043.md) | SynGX | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-044](passports/PRD-044.md) | SynAI | продукт-кандидат | product_or_offer_candidate | 3 |
| [PRD-045](passports/PRD-045.md) | IAM SE | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-046](passports/PRD-046.md) | IDM | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-047](passports/PRD-047.md) | SOWA | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-048](passports/PRD-048.md) | SOWA AI | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 2 |
| [PRD-049](passports/PRD-049.md) | Audit SE | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-050](passports/PRD-050.md) | ASOC Control Center | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-051](passports/PRD-051.md) | Orchestrator for Security Services | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-052](passports/PRD-052.md) | One-Time-Token | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-053](passports/PRD-053.md) | Works | семейство | family | 1 |
| [PRD-054](passports/PRD-054.md) | Works::TaskTracker | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-055](passports/PRD-055.md) | Works::Wiki | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-056](passports/PRD-056.md) | Works::SourceControl | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-057](passports/PRD-057.md) | Works::CodeScanner | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-058](passports/PRD-058.md) | Works::Architect | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-059](passports/PRD-059.md) | Works::Architect Hub | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-060](passports/PRD-060.md) | Works::Artifactory | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-061](passports/PRD-061.md) | Test Data Management | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-062](passports/PRD-062.md) | Overload | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-063](passports/PRD-063.md) | Works::OneWork | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-064](passports/PRD-064.md) | Works::Projects | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-065](passports/PRD-065.md) | Works::TestCulture | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-066](passports/PRD-066.md) | Works::Pipeliner | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-067](passports/PRD-067.md) | Works::TestAPI | продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-068](passports/PRD-068.md) | Works::API Mock & Contract Testing | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 1 |
| [PRD-069](passports/PRD-069.md) | Works::GigaIDE Cloud | продукт/редакция | edition_or_client | 2 |
| [PRD-070](passports/PRD-070.md) | Works::Liblic | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-071](passports/PRD-071.md) | Works::Autotest | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-072](passports/PRD-072.md) | Works::Developer Portal | продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-073](passports/PRD-073.md) | DevOps Tools | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-074](passports/PRD-074.md) | DevOps Pipeline Management | продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-075](passports/PRD-075.md) | GetDocs | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-076](passports/PRD-076.md) | Test Monitor | продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-077](passports/PRD-077.md) | GigaCode | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-078](passports/PRD-078.md) | GigaIDE Desktop PRO | продукт/редакция | edition_or_client | 2 |
| [PRD-079](passports/PRD-079.md) | GigaStudio | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-080](passports/PRD-080.md) | One Env | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-081](passports/PRD-081.md) | One UI | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-082](passports/PRD-082.md) | UI Kits | библиотека/набор | library_or_package | 2 |
| [PRD-083](passports/PRD-083.md) | Frontend High Load | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-084](passports/PRD-084.md) | Frontend Std | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-085](passports/PRD-085.md) | Backend | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-086](passports/PRD-086.md) | UI Workflow | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-087](passports/PRD-087.md) | Workflow | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 2 |
| [PRD-088](passports/PRD-088.md) | Low-code | семейство | family | 2 |
| [PRD-089](passports/PRD-089.md) | Flow | продукт-кандидат | product_or_offer_candidate | 3 |
| [PRD-090](passports/PRD-090.md) | DataSpace | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-091](passports/PRD-091.md) | Product360 | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-092](passports/PRD-092.md) | Product Pricing | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-093](passports/PRD-093.md) | Batch | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-094](passports/PRD-094.md) | Print | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-095](passports/PRD-095.md) | Document Generation | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 2 |
| [PRD-096](passports/PRD-096.md) | Report Designer | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-097](passports/PRD-097.md) | One Report | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-098](passports/PRD-098.md) | Exchange Rates | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-099](passports/PRD-099.md) | Addresses | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-100](passports/PRD-100.md) | Dictionaries | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-101](passports/PRD-101.md) | Content Management | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-102](passports/PRD-102.md) | SessionsData | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-103](passports/PRD-103.md) | Asynchronous Tasks | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-104](passports/PRD-104.md) | One Desk | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-105](passports/PRD-105.md) | Starting Manager | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-106](passports/PRD-106.md) | Карта ветерана | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-107](passports/PRD-107.md) | Monitor | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-108](passports/PRD-108.md) | View | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-109](passports/PRD-109.md) | Cost Calculator | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-110](passports/PRD-110.md) | Incident Manager | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-111](passports/PRD-111.md) | Application Configuration Manager | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-112](passports/PRD-112.md) | Configuration | продукт-кандидат; возможное пересечение | product_or_offer_candidate | 2 |
| [PRD-113](passports/PRD-113.md) | Controller Partner API | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-114](passports/PRD-114.md) | Works::GitVerse | продукт-кандидат | product_or_offer_candidate | 3 |
| [PRD-115](passports/PRD-115.md) | GitVerse AI Cup | платформенный сервис | product_or_offer_candidate | 1 |
| [PRD-116](passports/PRD-116.md) | SynGX CE | открытый проект/редакция | open_source_or_repository | 3 |
| [PRD-117](passports/PRD-117.md) | DataSpace CE | открытый проект/редакция | open_source_or_repository | 2 |
| [PRD-118](passports/PRD-118.md) | KubeLatte CE | открытый проект/редакция | open_source_or_repository | 3 |
| [PRD-119](passports/PRD-119.md) | SyTester CE | открытый проект/редакция | open_source_or_repository | 3 |
| [PRD-120](passports/PRD-120.md) | Ignite-go-client | открытый проект/редакция | open_source_or_repository | 2 |
| [PRD-121](passports/PRD-121.md) | Ignite-h2 | открытый проект/редакция | open_source_or_repository | 2 |
| [PRD-122](passports/PRD-122.md) | UI Kit EDS | открытый проект/редакция | open_source_or_repository | 2 |
| [PRD-123](passports/PRD-123.md) | ZAPP | открытый проект/редакция | open_source_or_repository | 2 |
| [PRD-124](passports/PRD-124.md) | Процессная аналитика от Сбера | распространяемое решение/кандидат | product_or_offer_candidate | 2 |
| [PRD-125](passports/PRD-125.md) | Навигатор BI | распространяемое решение/кандидат | product_or_offer_candidate | 2 |
| [PRD-126](passports/PRD-126.md) | Data Tracker | распространяемое решение/кандидат | product_or_offer_candidate | 2 |
| [PRD-127](passports/PRD-127.md) | Data Science от Сбера | распространяемое решение/кандидат | product_or_offer_candidate | 2 |
| [PRD-128](passports/PRD-128.md) | Dialog Enterprise Plus | распространяемое решение/кандидат | product_or_offer_candidate | 2 |
| [PRD-129](passports/PRD-129.md) | SaluteJazz | распространяемое решение/кандидат | product_or_offer_candidate | 2 |
| [PRD-130](passports/PRD-130.md) | Архитектурный консалтинг и ИТ-аудит | услуга | service | 2 |
| [PRD-131](passports/PRD-131.md) | Расширенная поддержка решений класса СУБД | услуга | service | 2 |
| [PRD-132](passports/PRD-132.md) | Platform V Synapse EDA | Историческое название/компонент | historical | 2 |
| [PRD-133](passports/PRD-133.md) | Reactive Stream Adapter | Компонент | component_or_feature | 2 |
| [PRD-134](passports/PRD-134.md) | Synapse Event Monitoring System (Mayak) | Компонент | component_or_feature | 2 |
| [PRD-135](passports/PRD-135.md) | Шедулер Event Mesh | Модуль | component_or_feature | 2 |
| [PRD-136](passports/PRD-136.md) | Synapse Cloud Event Streaming Processing | Компонент | component_or_feature | 2 |
| [PRD-137](passports/PRD-137.md) | Интерсепторы Event Mesh | Модули | component_or_feature | 2 |
| [PRD-138](passports/PRD-138.md) | Event Mesh Integration Portal | Компонент | component_or_feature | 2 |
| [PRD-139](passports/PRD-139.md) | GigaChat | Внешняя зависимость | external_technology_or_offer | 1 |
| [PRD-140](passports/PRD-140.md) | GitVerse Education Pack | Комплект | product_or_offer_candidate | 1 |
| [PRD-141](passports/PRD-141.md) | SmartClass | Платформа-кандидат | product_or_offer_candidate | 1 |
| [PRD-142](passports/PRD-142.md) | Platform V IAM | Продукт/название | product_or_offer_candidate | 2 |
| [PRD-143](passports/PRD-143.md) | ПАК СберТех и ENTERPRISE | Комплекс | product_or_offer_candidate | 2 |
| [PRD-144](passports/PRD-144.md) | GitVerse локальная версия | Редакция/поставка | edition_or_client | 2 |
| [PRD-145](passports/PRD-145.md) | GitVerse SaaS / Free | Тариф/поставка | edition_or_client | 1 |
| [PRD-146](passports/PRD-146.md) | АТаблица | Сторонний продукт | external_technology_or_offer | 2 |
| [PRD-147](passports/PRD-147.md) | СОДА | Заказная система клиента | internal_or_customer_system | 1 |
| [PRD-148](passports/PRD-148.md) | DB Advisor | Опциональный компонент | component_or_feature | 2 |
| [PRD-149](passports/PRD-149.md) | AI-agent Database | Внутренний компонент хранения | internal_or_customer_system | 2 |
| [PRD-150](passports/PRD-150.md) | GitVerse каталог навыков | Функциональность | component_or_feature | 2 |
| [PRD-151](passports/PRD-151.md) | DataSpace ИИ-навыки | Функциональность | component_or_feature | 3 |
| [PRD-152](passports/PRD-152.md) | GitVerse агентный конвейер | Функциональность | component_or_feature | 2 |
| [PRD-153](passports/PRD-153.md) | GigaCode CLI | Инструмент/интерфейс | component_or_feature | 2 |
| [PRD-154](passports/PRD-154.md) | ИИ-агент технических писателей | Инженерная разработка/репозиторий | open_source_or_repository | 3 |
| [PRD-155](passports/PRD-155.md) | GigaIDE | Продукт | product_or_offer_candidate | 2 |
| [PRD-156](passports/PRD-156.md) | OceanBase | Сторонняя технологическая основа | external_technology_or_offer | 1 |
| [PRD-157](passports/PRD-157.md) | ClickHouse | Сторонняя технологическая основа | external_technology_or_offer | 1 |
| [PRD-158](passports/PRD-158.md) | Platform V Service Layer | Исторический набор продуктов | historical | 1 |
| [PRD-159](passports/PRD-159.md) | Business Applications: мастер-данные | Ненормализованный продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-160](passports/PRD-160.md) | Business Applications: продуктовый каталог | Ненормализованный продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-161](passports/PRD-161.md) | Business Applications: поиск | Ненормализованный продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-162](passports/PRD-162.md) | Project Capacity Policy (PCP) | Концепция/механизм | component_or_feature | 1 |
| [PRD-163](passports/PRD-163.md) | Корпоративный портал СберТеха | Внутренняя ИС | internal_or_customer_system | 2 |
| [PRD-164](passports/PRD-164.md) | Трайбы и подразделения | Модуль корпоративного портала | component_or_feature | 2 |
| [PRD-165](passports/PRD-165.md) | Сообщества | Модуль корпоративного портала | component_or_feature | 2 |
| [PRD-166](passports/PRD-166.md) | Песочница глубокого анализа ПО | Технологический компонент | component_or_feature | 3 |
| [PRD-167](passports/PRD-167.md) | Защищённый портал-репозиторий проверки ПО | Внутренняя/клиентская ИС | internal_or_customer_system | 3 |
| [PRD-168](passports/PRD-168.md) | Jenkins | Сторонняя технология | external_technology_or_offer | 2 |
| [PRD-169](passports/PRD-169.md) | Confluence | Сторонняя технология | external_technology_or_offer | 2 |
| [PRD-170](passports/PRD-170.md) | Recovery Catalog | компонент/зависимость | component_or_feature | 1 |
| [PRD-171](passports/PRD-171.md) | FUSE-драйвер CopyWala | компонент/зависимость | component_or_feature | 1 |
| [PRD-172](passports/PRD-172.md) | Контейнер резервных копий CopyWala | компонент/зависимость | component_or_feature | 1 |
| [PRD-173](passports/PRD-173.md) | Помощник по блокировкам | компонент/зависимость | component_or_feature | 1 |
| [PRD-174](passports/PRD-174.md) | Corax Schema Registry | компонент/зависимость | component_or_feature | 2 |
| [PRD-175](passports/PRD-175.md) | Corax MirrorMaker | компонент/зависимость | component_or_feature | 2 |
| [PRD-176](passports/PRD-176.md) | Corax UI | компонент/зависимость | component_or_feature | 2 |
| [PRD-177](passports/PRD-177.md) | Qdrant (QDNT) | компонент/зависимость | component_or_feature | 2 |
| [PRD-178](passports/PRD-178.md) | Deploy Tools (CDJE) | компонент/зависимость | component_or_feature | 1 |
| [PRD-179](passports/PRD-179.md) | GigaID | внешний сервис-кандидат | external_technology_or_offer | 1 |
| [PRD-180](passports/PRD-180.md) | Works::Orchestra R | продукт-кандидат | product_or_offer_candidate | 2 |
| [PRD-181](passports/PRD-181.md) | Flow Engine | компонент | component_or_feature | 1 |
| [PRD-182](passports/PRD-182.md) | Flow TaskList | компонент | component_or_feature | 1 |
| [PRD-183](passports/PRD-183.md) | BPM User Plane | компонент | component_or_feature | 1 |
| [PRD-184](passports/PRD-184.md) | Flow Designer | компонент | component_or_feature | 1 |
| [PRD-185](passports/PRD-185.md) | Плеер форм Flow | компонент | component_or_feature | 1 |
| [PRD-186](passports/PRD-186.md) | Конструктор веб-приложений Flow | компонент | component_or_feature | 1 |
| [PRD-187](passports/PRD-187.md) | Интеграционные плагины Hibernate | компонент | component_or_feature | 2 |
| [PRD-188](passports/PRD-188.md) | STOR | компонент | component_or_feature | 1 |
| [PRD-189](passports/PRD-189.md) | ScanWork | компонент | component_or_feature | 1 |
| [PRD-190](passports/PRD-190.md) | GitVerse Migration Tool (gmt) | компонент/утилита | component_or_feature | 1 |
| [PRD-191](passports/PRD-191.md) | GitTech (GITT) | компонент | component_or_feature | 1 |
| [PRD-192](passports/PRD-192.md) | CodeWork (VCSE) | компонент | component_or_feature | 1 |
| [PRD-193](passports/PRD-193.md) | CIWork / CDWork (JSSE) | компонент | component_or_feature | 1 |
| [PRD-194](passports/PRD-194.md) | PipeWork (DPMS) | компонент | component_or_feature | 1 |
| [PRD-195](passports/PRD-195.md) | RepoWork (RGSE) | компонент | component_or_feature | 1 |
| [PRD-196](passports/PRD-196.md) | FOSSWork (FOSE) | компонент | component_or_feature | 1 |
| [PRD-197](passports/PRD-197.md) | Delivery Tools (DTDS) | компонент | component_or_feature | 1 |
| [PRD-198](passports/PRD-198.md) | GigaCode Desktop | клиентское приложение | edition_or_client | 1 |
| [PRD-199](passports/PRD-199.md) | GigaCode для VS Code | IDE-плагин | edition_or_client | 1 |
| [PRD-200](passports/PRD-200.md) | GigaCode для GigaIDE и JetBrains | IDE-плагин | edition_or_client | 1 |
| [PRD-201](passports/PRD-201.md) | GigaIDE Desktop Community | редакция | edition_or_client | 1 |
| [PRD-202](passports/PRD-202.md) | GigaCode-ассистент на GitVerse | функциональность веб-чата | component_or_feature | 1 |
| [PRD-203](passports/PRD-203.md) | GigaCode-агент / AI PR agent | функциональность ревью | component_or_feature | 1 |
| [PRD-204](passports/PRD-204.md) | GigaCode-разработчик (Task2PR) | агент-исполнитель задач | component_or_feature | 1 |
| [PRD-205](passports/PRD-205.md) | Агентные сессии GitVerse | интерактивная облачная среда агента | component_or_feature | 1 |
| [PRD-206](passports/PRD-206.md) | AI workflow-сценарии GitVerse | механизм автоматизации | component_or_feature | 1 |
| [PRD-207](passports/PRD-207.md) | GitVerse MCP | удалённый MCP-сервис | component_or_feature | 1 |
| [PRD-208](passports/PRD-208.md) | Каталог MCP-серверов GitVerse | витрина маркетплейса | component_or_feature | 1 |
| [PRD-209](passports/PRD-209.md) | GigaCode: разбор ошибок CI/CD | функциональность | component_or_feature | 1 |
| [PRD-210](passports/PRD-210.md) | GigaCode: генерация сообщения коммита | функциональность | component_or_feature | 1 |
| [PRD-211](passports/PRD-211.md) | gitverse-llm-proxy (Bifrost) | компонент/идентичность уточнить | component_or_feature | 1 |
| [PRD-212](passports/PRD-212.md) | SOWA AI Agent | встроенная функция настройки шлюза | component_or_feature | 2 |
| [PRD-213](passports/PRD-213.md) | One Report: ИИ-агент | встроенная функциональность | component_or_feature | 2 |
| [PRD-214](passports/PRD-214.md) | Pangolin Tuner | утилита | component_or_feature | 1 |
| [PRD-215](passports/PRD-215.md) | Pangolin Installer | утилита | component_or_feature | 1 |
| [PRD-216](passports/PRD-216.md) | grid-center-plugin | плагин | edition_or_client | 1 |
| [PRD-217](passports/PRD-217.md) | OLAP (OLAP) | компонент | component_or_feature | 1 |
| [PRD-218](passports/PRD-218.md) | MDX for OLAP (MDXK) | компонент | component_or_feature | 1 |
| [PRD-219](passports/PRD-219.md) | SberOLAP Suite (SBOS) | плагин | edition_or_client | 1 |
| [PRD-220](passports/PRD-220.md) | DataMarts (DTMS) | компонент | component_or_feature | 1 |
| [PRD-221](passports/PRD-221.md) | copywala-vdb | утилита | component_or_feature | 1 |
| [PRD-222](passports/PRD-222.md) | Поисковый движок (SRHX) | компонент | component_or_feature | 1 |
| [PRD-223](passports/PRD-223.md) | OpenSearch Dashboards (SRHD) | компонент | component_or_feature | 1 |
| [PRD-224](passports/PRD-224.md) | DataPrepper (SRHP) | компонент | component_or_feature | 1 |
| [PRD-225](passports/PRD-225.md) | Сервис межкластерной индексации (CCIX) | компонент | component_or_feature | 1 |
| [PRD-226](passports/PRD-226.md) | Прикладной роутер (APPR) | компонент | component_or_feature | 1 |
| [PRD-227](passports/PRD-227.md) | Маршрутизация (RTEF) | компонент | component_or_feature | 1 |
| [PRD-228](passports/PRD-228.md) | Data Transfer Orchestrator (ASDT) | компонент | component_or_feature | 1 |
| [PRD-229](passports/PRD-229.md) | Platform V Data Tools | продукт-кандидат | product_or_offer_candidate | 1 |
| [PRD-230](passports/PRD-230.md) | Прикладной журнал (APLJ) | компонент | component_or_feature | 1 |
| [PRD-231](passports/PRD-231.md) | Radish (RDSH) | компонент-кандидат | component_or_feature | 2 |
| [PRD-232](passports/PRD-232.md) | Index Search ETL / IDXS | компонент-кандидат | component_or_feature | 1 |
| [PRD-233](passports/PRD-233.md) | Архивирование (ARCH) | компонент | component_or_feature | 1 |
| [PRD-234](passports/PRD-234.md) | datamarts-audit | компонент | component_or_feature | 1 |
| [PRD-235](passports/PRD-235.md) | Adapter Exchange Lite (AELT) | компонент | component_or_feature | 1 |
| [PRD-236](passports/PRD-236.md) | App Hub Application Controller (AHAC) | компонент | component_or_feature | 1 |
| [PRD-237](passports/PRD-237.md) | JMS Gateway (ASGT) | компонент | component_or_feature | 1 |
| [PRD-238](passports/PRD-238.md) | Сбор и анализ метрик (GATM) | компонент | component_or_feature | 1 |
| [PRD-239](passports/PRD-239.md) | JDBC Gateway (JDBC) | компонент | component_or_feature | 1 |
| [PRD-240](passports/PRD-240.md) | Граничный прокси (IGEG) | компонент | component_or_feature | 1 |
| [PRD-241](passports/PRD-241.md) | Управление ключами и сертификатами (KACM) | компонент | component_or_feature | 1 |
| [PRD-242](passports/PRD-242.md) | KubeLatte (KBLT) | компонент | component_or_feature | 1 |
| [PRD-243](passports/PRD-243.md) | Kafka Gateway (KFGT) | компонент | component_or_feature | 1 |
| [PRD-244](passports/PRD-244.md) | Low-Code Integration Designer (LIND) | компонент | component_or_feature | 1 |
| [PRD-245](passports/PRD-245.md) | MarketPlace Service Mesh (MPSM) | компонент | component_or_feature | 1 |
| [PRD-246](passports/PRD-246.md) | 1C Universal Integration Plugin (OCPL) | компонент | component_or_feature | 1 |
| [PRD-247](passports/PRD-247.md) | Управление политиками / Istio SE (POLM) | компонент | component_or_feature | 1 |
| [PRD-248](passports/PRD-248.md) | SAP Gateway (SAPG) | компонент | component_or_feature | 1 |
| [PRD-249](passports/PRD-249.md) | Synapse Distributed Transaction Manager (SDTM) | компонент | component_or_feature | 1 |
| [PRD-250](passports/PRD-250.md) | Сервисный прокси (SVPX) | компонент | component_or_feature | 1 |
| [PRD-251](passports/PRD-251.md) | Synapse Ansible Provider (SYAP) | компонент | component_or_feature | 1 |
| [PRD-252](passports/PRD-252.md) | Synapse operator (SYOP) | компонент | component_or_feature | 1 |
| [PRD-253](passports/PRD-253.md) | SyTester (SYTE) | компонент | component_or_feature | 1 |
| [PRD-254](passports/PRD-254.md) | Visual SSM (VISL) | компонент | component_or_feature | 1 |
| [PRD-255](passports/PRD-255.md) | Синапс.Брокер сообщений (SMBX) | компонент | component_or_feature | 1 |
| [PRD-256](passports/PRD-256.md) | File Exchange Integration Adapter (FXIA) | компонент | component_or_feature | 1 |
| [PRD-257](passports/PRD-257.md) | MICRo Integration Runtime (MICR) | компонент | component_or_feature | 1 |
| [PRD-258](passports/PRD-258.md) | APIO | компонент | component_or_feature | 1 |
| [PRD-259](passports/PRD-259.md) | MCP Gateway API Mesh | функциональный паттерн | component_or_feature | 1 |
| [PRD-260](passports/PRD-260.md) | Сервис управления событийными доменами (EDMS) | компонент | component_or_feature | 1 |
| [PRD-261](passports/PRD-261.md) | Сервис передачи событий (EVTD) | компонент | component_or_feature | 1 |
| [PRD-262](passports/PRD-262.md) | Сервис междоменной репликации (SEDR) | компонент | component_or_feature | 1 |
| [PRD-263](passports/PRD-263.md) | Сервис потоковой обработки (EVTP) | компонент | component_or_feature | 1 |
| [PRD-264](passports/PRD-264.md) | EVPT | компонент | component_or_feature | 1 |
| [PRD-265](passports/PRD-265.md) | Cordon (CRDN) | компонент | component_or_feature | 1 |
| [PRD-266](passports/PRD-266.md) | File storage gateway (FSGW) | компонент | component_or_feature | 1 |
| [PRD-267](passports/PRD-267.md) | File transfer (FTRF) | компонент | component_or_feature | 1 |
| [PRD-268](passports/PRD-268.md) | Micro File Exchange (MFEX) | компонент | component_or_feature | 1 |
| [PRD-269](passports/PRD-269.md) | Micro File Project Manager (MFPM) | компонент | component_or_feature | 1 |
| [PRD-270](passports/PRD-270.md) | Транспортная файловая система (TFSX) | компонент | component_or_feature | 1 |
| [PRD-271](passports/PRD-271.md) | Extended FTP Server (XFTP) | компонент | component_or_feature | 1 |
| [PRD-272](passports/PRD-272.md) | Adapter Exchange (MAIL) | компонент | component_or_feature | 1 |
| [PRD-273](passports/PRD-273.md) | Adapter Exchange (ADEX) | компонент | component_or_feature | 1 |
| [PRD-274](passports/PRD-274.md) | Unimapper (UNIM) | компонент | component_or_feature | 1 |
| [PRD-275](passports/PRD-275.md) | Synapse Management Console (SMCX) | компонент | component_or_feature | 1 |
| [PRD-276](passports/PRD-276.md) | Synapse Rate Limiter | компонент | component_or_feature | 1 |
| [PRD-277](passports/PRD-277.md) | Corax (KFKA) | компонент | component_or_feature | 1 |
| [PRD-278](passports/PRD-278.md) | SynGX (SNGX) | компонент | component_or_feature | 1 |
| [PRD-279](passports/PRD-279.md) | SynAI Autoscaler | компонент | component_or_feature | 1 |
| [PRD-280](passports/PRD-280.md) | Metrics Predictor (PREM) | компонент | component_or_feature | 1 |
| [PRD-281](passports/PRD-281.md) | Workload Digital Twin (WLDT) | компонент | component_or_feature | 1 |
| [PRD-282](passports/PRD-282.md) | SynAI Tools (SYTL) | компонент | component_or_feature | 1 |
| [PRD-283](passports/PRD-283.md) | Colocator (CLCT) | исторический компонент | historical | 1 |
| [PRD-284](passports/PRD-284.md) | Ai Anomaly Detection (ANOM) | исторический компонент | historical | 1 |
| [PRD-285](passports/PRD-285.md) | Инструмент нагрузочного тестирования Service Mesh (LTST) | компонент | component_or_feature | 1 |
| [PRD-286](passports/PRD-286.md) | Сервис трассировки (TRAS) | исторический компонент | historical | 1 |
| [PRD-287](passports/PRD-287.md) | KeyCloak.SE (KCSE) | компонент | component_or_feature | 1 |
| [PRD-288](passports/PRD-288.md) | IAM Proxy (AUTH) | компонент | component_or_feature | 1 |
| [PRD-289](passports/PRD-289.md) | IDM Engine (IDMX) | компонент | component_or_feature | 1 |
| [PRD-290](passports/PRD-290.md) | IDMC | компонент | component_or_feature | 1 |
| [PRD-291](passports/PRD-291.md) | idmx-datapipe | дополнительный сервис | product_or_offer_candidate | 1 |
| [PRD-292](passports/PRD-292.md) | OTTS | компонент | component_or_feature | 1 |
| [PRD-293](passports/PRD-293.md) | OTT Sidecar (OTSI) | компонент | component_or_feature | 1 |
| [PRD-294](passports/PRD-294.md) | OTKM | SDK | sdk | 1 |
| [PRD-295](passports/PRD-295.md) | OTCL | утилита | component_or_feature | 1 |
| [PRD-296](passports/PRD-296.md) | AUDT | компонент | component_or_feature | 1 |
| [PRD-297](passports/PRD-297.md) | AUDC | клиентский модуль | edition_or_client | 1 |
| [PRD-298](passports/PRD-298.md) | audit2-proxy (AUDP) | компонент | component_or_feature | 1 |
| [PRD-299](passports/PRD-299.md) | SASTMASTER | модуль | component_or_feature | 1 |
| [PRD-300](passports/PRD-300.md) | SCAMASTER | модуль | component_or_feature | 1 |
| [PRD-301](passports/PRD-301.md) | ASOC-DASTMASTER | модуль исторической версии | historical | 1 |
| [PRD-302](passports/PRD-302.md) | ASOC-fuzz | модуль исторической версии | historical | 1 |
| [PRD-303](passports/PRD-303.md) | ASOC CLI | утилита | component_or_feature | 1 |
| [PRD-304](passports/PRD-304.md) | ASOC microfrontend | компонент | component_or_feature | 1 |
| [PRD-305](passports/PRD-305.md) | ORCH | компонент | component_or_feature | 1 |
| [PRD-306](passports/PRD-306.md) | sandcore | модуль ORCH | component_or_feature | 1 |
| [PRD-307](passports/PRD-307.md) | Fuzzing Hashing Tool (GENS) | компонент | component_or_feature | 1 |
| [PRD-308](passports/PRD-308.md) | STAS | компонент | component_or_feature | 1 |
| [PRD-309](passports/PRD-309.md) | SCAD | компонент | component_or_feature | 1 |
| [PRD-310](passports/PRD-310.md) | Лаборатория проверки ПО — экспертная услуга | профессиональная услуга | service | 1 |
| [PRD-311](passports/PRD-311.md) | Лаборатория проверки ПО — поставка в контур заказчика | комплексное предложение | product_or_offer_candidate | 1 |
| [PRD-312](passports/PRD-312.md) | Лаборатория проверки ПО — подписка на отчеты | подписной сервис | product_or_offer_candidate | 1 |
| [PRD-313](passports/PRD-313.md) | Request Validator (REQV) | исторический компонент | historical | 1 |
| [PRD-314](passports/PRD-314.md) | K8S Core (K8SC) | компонент | component_or_feature | 1 |
| [PRD-315](passports/PRD-315.md) | Utilities (K8SU) | компонент | component_or_feature | 1 |
| [PRD-316](passports/PRD-316.md) | HyperSight (K8SO) | компонент | component_or_feature | 1 |
| [PRD-317](passports/PRD-317.md) | K8S Artificial Intelligence (K8SI) | компонент | component_or_feature | 1 |
| [PRD-318](passports/PRD-318.md) | DropApp Certified (K8SF) | вариант поставки | edition_or_client | 1 |
| [PRD-319](passports/PRD-319.md) | DropApp Plus (K8SP) | вариант поставки | edition_or_client | 1 |
| [PRD-320](passports/PRD-320.md) | Dapp-operator | компонент | component_or_feature | 1 |
| [PRD-321](passports/PRD-321.md) | dactl | утилита | component_or_feature | 1 |
| [PRD-322](passports/PRD-322.md) | SberLinux UBI | образ поставки | edition_or_client | 1 |
| [PRD-323](passports/PRD-323.md) | convert2sl | утилита | component_or_feature | 1 |
| [PRD-324](passports/PRD-324.md) | SberLinux OS Server Certified (SLOF) | вариант поставки | edition_or_client | 1 |
| [PRD-325](passports/PRD-325.md) | Базовая ОС (CORE) | компонент | component_or_feature | 1 |
| [PRD-326](passports/PRD-326.md) | STAK (Virtualization) | компонент | component_or_feature | 1 |
| [PRD-327](passports/PRD-327.md) | LCMP (Lifecycle Manager) | компонент | component_or_feature | 1 |
| [PRD-328](passports/PRD-328.md) | KLAS (Kolla-ansible) | компонент | component_or_feature | 1 |
| [PRD-329](passports/PRD-329.md) | HYRV (Virtualization) | компонент / образ | component_or_feature | 1 |
| [PRD-330](passports/PRD-330.md) | Stack PowerOps | сервис / принадлежность уточнить | product_or_offer_candidate | 1 |
| [PRD-331](passports/PRD-331.md) | PS3-Server | компонент | component_or_feature | 1 |
| [PRD-332](passports/PRD-332.md) | SDS (S-UP) | компонент | component_or_feature | 1 |
| [PRD-333](passports/PRD-333.md) | ps3-deployer | утилита | component_or_feature | 1 |
| [PRD-334](passports/PRD-334.md) | Unimon (MONA) | компонент | component_or_feature | 1 |
| [PRD-335](passports/PRD-335.md) | Indicator (INDA) | компонент | component_or_feature | 1 |
| [PRD-336](passports/PRD-336.md) | Abyss (LGDB) | компонент | component_or_feature | 1 |
| [PRD-337](passports/PRD-337.md) | Журналирование (LOGA) | компонент | component_or_feature | 1 |
| [PRD-338](passports/PRD-338.md) | Alert Manager (ALRT) | компонент | component_or_feature | 1 |
| [PRD-339](passports/PRD-339.md) | Business activity monitoring (BAMN) | компонент | component_or_feature | 1 |
| [PRD-340](passports/PRD-340.md) | Единый коллектор телеметрии (COTE) | компонент | component_or_feature | 1 |
| [PRD-341](passports/PRD-341.md) | AIOM | компонент | component_or_feature | 1 |
| [PRD-342](passports/PRD-342.md) | Business services (BUSE) | компонент | component_or_feature | 1 |
| [PRD-343](passports/PRD-343.md) | Агент LOGA (ALOG) | компонент | component_or_feature | 1 |
| [PRD-344](passports/PRD-344.md) | Единый клиент Monitor (MSDK) | компонент | component_or_feature | 1 |
| [PRD-345](passports/PRD-345.md) | Агент сбора телеметрии (EVVA) | компонент | component_or_feature | 1 |
| [PRD-346](passports/PRD-346.md) | Micro Frontend (MIND) | компонент | component_or_feature | 1 |
| [PRD-347](passports/PRD-347.md) | Основной модуль визуализации (GRAF) | компонент | component_or_feature | 1 |
| [PRD-348](passports/PRD-348.md) | Библиотека плагинов View (PLUG) | компонент | component_or_feature | 1 |
| [PRD-349](passports/PRD-349.md) | Grafana Image Renderer (GRIR) | компонент | component_or_feature | 1 |
| [PRD-350](passports/PRD-350.md) | Cost Calculator (SZUX) | компонент | component_or_feature | 1 |
| [PRD-351](passports/PRD-351.md) | szux-vmagent | модуль / зависимость | component_or_feature | 1 |
| [PRD-352](passports/PRD-352.md) | Устранение сбойных ситуаций (USSX) | компонент | component_or_feature | 1 |
| [PRD-353](passports/PRD-353.md) | Обработка ошибок (ERRM) | модуль | component_or_feature | 1 |
| [PRD-354](passports/PRD-354.md) | PACMAN (CFGA) | компонент | component_or_feature | 1 |
| [PRD-355](passports/PRD-355.md) | Управление параметрами (CFGE) | исторический компонент | historical | 1 |
| [PRD-356](passports/PRD-356.md) | svc-ui-backend (CPA) | сервис | product_or_offer_candidate | 1 |
| [PRD-357](passports/PRD-357.md) | svc-billing (CPA) | сервис | product_or_offer_candidate | 1 |
| [PRD-358](passports/PRD-358.md) | Platform V Functions | исторический продукт-кандидат | historical | 2 |
| [PRD-359](passports/PRD-359.md) | Веб-калькулятор бюджета ИИ-сервисов | веб-инструмент / не самостоятельная поставка | edition_or_client | 1 |
| [PRD-360](passports/PRD-360.md) | DSPC — DataSpace Core | компонент | component_or_feature | 1 |
| [PRD-361](passports/PRD-361.md) | DSMC — DataSpace MultiCore | компонент | component_or_feature | 1 |
| [PRD-362](passports/PRD-362.md) | DSAI — помощник DataSpace | компонент | component_or_feature | 1 |
| [PRD-363](passports/PRD-363.md) | DSLB — DS Lab | компонент | component_or_feature | 1 |
| [PRD-364](passports/PRD-364.md) | DataSpace SDK | библиотека | library_or_package | 1 |
| [PRD-365](passports/PRD-365.md) | model-api-generator-maven-plugin | утилита | component_or_feature | 1 |
| [PRD-366](passports/PRD-366.md) | PD36 — Product360 | компонент | component_or_feature | 1 |
| [PRD-367](passports/PRD-367.md) | Dynamic Decisions | альтернативное название-кандидат | product_or_offer_candidate | 1 |
| [PRD-368](passports/PRD-368.md) | DYPX — Динамический прайсинг | компонент | component_or_feature | 1 |
| [PRD-369](passports/PRD-369.md) | TASK — Batch Tasks | компонент | component_or_feature | 1 |
| [PRD-370](passports/PRD-370.md) | SCHD — Batch Scheduler | компонент | component_or_feature | 1 |
| [PRD-371](passports/PRD-371.md) | BATU — Batch UI | компонент | component_or_feature | 1 |
| [PRD-372](passports/PRD-372.md) | ASYT — Asynchronous Tasks | компонент | component_or_feature | 1 |
| [PRD-373](passports/PRD-373.md) | DCGN — сервис генерации документов | компонент | component_or_feature | 1 |
| [PRD-374](passports/PRD-374.md) | Template provider | подкомпонент | component_or_feature | 1 |
| [PRD-375](passports/PRD-375.md) | Template registry | подкомпонент | component_or_feature | 1 |
| [PRD-376](passports/PRD-376.md) | Docgen service | подкомпонент | component_or_feature | 1 |
| [PRD-377](passports/PRD-377.md) | Report Kit | составная часть пакета | library_or_package | 1 |
| [PRD-378](passports/PRD-378.md) | GCKN — дизайнер шаблонов | компонент | component_or_feature | 1 |
| [PRD-379](passports/PRD-379.md) | GCKS | компонент | component_or_feature | 1 |
| [PRD-380](passports/PRD-380.md) | GCAI — агент верстки | компонент | component_or_feature | 1 |
| [PRD-381](passports/PRD-381.md) | OCR (GCAI) | подкомпонент | component_or_feature | 1 |
| [PRD-382](passports/PRD-382.md) | Template Generator (GCAI) | подкомпонент | component_or_feature | 1 |
| [PRD-383](passports/PRD-383.md) | SDCT | внешний сервис-кандидат | external_technology_or_offer | 1 |
| [PRD-384](passports/PRD-384.md) | FIAS — поиск адресов | компонент | component_or_feature | 1 |
| [PRD-385](passports/PRD-385.md) | DDOW — загрузка справочников | компонент | component_or_feature | 1 |
| [PRD-386](passports/PRD-386.md) | LNSE — справочные данные | компонент | component_or_feature | 1 |
| [PRD-387](passports/PRD-387.md) | CRTX — Курсы валют | компонент | component_or_feature | 1 |
| [PRD-388](passports/PRD-388.md) | UFTM — динамический контент | компонент | component_or_feature | 1 |
| [PRD-389](passports/PRD-389.md) | SUSD — сессионные данные | компонент | component_or_feature | 1 |
| [PRD-390](passports/PRD-390.md) | SMGX — Стартовый менеджер | компонент | component_or_feature | 1 |
| [PRD-391](passports/PRD-391.md) | UIWF — Workflow | компонент | component_or_feature | 1 |
| [PRD-392](passports/PRD-392.md) | UIUF — UFSUI | компонент | component_or_feature | 1 |
| [PRD-393](passports/PRD-393.md) | ENDS — инженерная дизайн-система | компонент | component_or_feature | 1 |
| [PRD-394](passports/PRD-394.md) | STLR — Styler | компонент | component_or_feature | 1 |
| [PRD-395](passports/PRD-395.md) | IAGW — Внутренний шлюз ЕФС | исторический компонент | historical | 1 |
| [PRD-396](passports/PRD-396.md) | MONE — Прикладной мониторинг | исторический компонент | historical | 1 |
| [PRD-397](passports/PRD-397.md) | AUTZ — Объединенный сервис авторизации | исторический компонент | historical | 1 |
| [PRD-398](passports/PRD-398.md) | UI Kit CE | открытая библиотека/редакция | library_or_package | 1 |
| [PRD-399](passports/PRD-399.md) | it-glossary | справочный репозиторий | open_source_or_repository | 1 |
| [PRD-400](passports/PRD-400.md) | ossreport | исследовательский репозиторий | open_source_or_repository | 1 |
| [PRD-401](passports/PRD-401.md) | One Nio | внешняя технология / вклад сообщества | external_technology_or_offer | 1 |
| [PRD-402](passports/PRD-402.md) | dataspace-builder | публикуемый пакет | library_or_package | 1 |
| [PRD-403](passports/PRD-403.md) | dataspace-app | публикуемый пакет | library_or_package | 1 |
| [PRD-404](passports/PRD-404.md) | ru.sbertech.dataspace.sdk:pprb-client-bom | Maven BOM | library_or_package | 1 |
| [PRD-405](passports/PRD-405.md) | Агент логирования от Сбера (Task Mining) | распространяемый продукт | product_or_offer_candidate | 1 |
| [PRD-406](passports/PRD-406.md) | Пилотный проект Процессной аналитики | профессиональная услуга | service | 1 |
| [PRD-407](passports/PRD-407.md) | Цифровой аудит Процессной аналитики | профессиональная услуга | service | 1 |
| [PRD-408](passports/PRD-408.md) | AI-агент / AI-ассистент Process Mining | встроенная функция | component_or_feature | 1 |
| [PRD-409](passports/PRD-409.md) | ИИ-помощник Data Tracker | анонсированная встроенная функция | component_or_feature | 1 |
| [PRD-410](passports/PRD-410.md) | SaluteJazz SDK | SDK внешнего продукта | external_technology_or_offer | 1 |
| [PRD-411](passports/PRD-411.md) | GitVerse Go SDK | SDK | sdk | 1 |
| [PRD-412](passports/PRD-412.md) | GitVerse REST API Description | репозиторий спецификаций | open_source_or_repository | 1 |
| [PRD-413](passports/PRD-413.md) | ZAPP upstream Домклик | внешний исторический проект | historical | 1 |
| [PRD-414](passports/PRD-414.md) | Jazz Вебинар | функциональное предложение внешнего продукта | external_technology_or_offer | 1 |
| [PRD-415](passports/PRD-415.md) | Jazz XR | функциональное предложение внешнего продукта | external_technology_or_offer | 1 |
| [PRD-416](passports/PRD-416.md) | Панель администрирования Агента логирования | компонент внешнего продукта | external_technology_or_offer | 1 |
| [PRD-417](passports/PRD-417.md) | Заявочный комплекс СберТеха | внутренняя ИС | internal_or_customer_system | 1 |
| [PRD-418](passports/PRD-418.md) | Тезис (СЭД СберТеха) | сторонняя ИС / инсталляция | internal_or_customer_system | 1 |
| [PRD-419](passports/PRD-419.md) | UserManager | внутренняя ИС-кандидат | internal_or_customer_system | 1 |
| [PRD-420](passports/PRD-420.md) | Внутренняя система сбора кадровых данных | внутренняя ИС (название неизвестно) | internal_or_customer_system | 1 |
| [PRD-421](passports/PRD-421.md) | 1С (инсталляция СберТеха) | сторонняя ИС | external_technology_or_offer | 1 |
| [PRD-422](passports/PRD-422.md) | SharePoint — прежний интранет | историческая сторонняя ИС | historical | 1 |
| [PRD-423](passports/PRD-423.md) | Jira | историческая сторонняя технология | historical | 1 |
| [PRD-424](passports/PRD-424.md) | Bitbucket | историческая сторонняя технология | historical | 1 |
| [PRD-425](passports/PRD-425.md) | Автоматизация quality gates Pangolin | внутренний инженерный инструмент | internal_or_customer_system | 1 |
| [PRD-426](passports/PRD-426.md) | Маяк — внутренний мониторинг | внутренний инженерный сервис | internal_or_customer_system | 1 |
| [PRD-427](passports/PRD-427.md) | Корпоративная платформа обучения Сбера | групповая ИС (название неизвестно) | product_or_offer_candidate | 1 |
| [PRD-428](passports/PRD-428.md) | ИИ-анализ журналов приёмочного тестирования | внутренняя разработка-кандидат | internal_or_customer_system | 1 |
| [PRD-429](passports/PRD-429.md) | Технологическая платформа Platform V — запись №10975 | внешняя юридическая запись / семейство | legal_record | 1 |
| [PRD-430](passports/PRD-430.md) | Портал отчётов лаборатории проверки ПО | клиентский сервис / ИС-кандидат | internal_or_customer_system | 1 |
