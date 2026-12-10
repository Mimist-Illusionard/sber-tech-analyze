# Аудит аналогов и доказательная база

Ниже — результаты согласованного исследования и ссылки для проверки Codex. «Не подтверждено» не означает «невозможно». Не утверждать отсутствие закрытых разработок. В текущем комплекте дополнительно сверены публичные материалы DPM, SyTester и Antithesis; остальные ссылки перенесены из ранее обсуждённого исследования и требуют повторной проверки конкретных версий/фрагментов при использовании в новых фактических утверждениях. Не использовать сниппет вместо полного доказательства.

| Решение СберТеха | На какой вопрос отвечает | Отношение к ChangeTwin |
|---|---|---|
| CodeScanner PRD-057 | Есть ли проблемы качества/безопасности кода? | Сигнал анализа, не доказательство корректности перехода |
| Architect/Hub PRD-058/059 | Как связаны элементы архитектуры? | Входные модели, не испытание исполняемого перехода |
| GitVerse PRD-114 | Как вести код, PR и проверки? | Точка интеграции; собственные webhooks/CI не дублировать |
| DPM PRD-074 / Orchestra R PRD-180 | Выполнены ли Quality Gates и этапы поставки? | Наиболее логичный хост модуля; специализированная генерация переходов не подтверждена |
| SynAI PRD-044, WLDT PRD-281 | Как меняется нагрузка и масштабирование? | Смежная модель; не приписывать проверку бизнес-инвариантов |
| SyTester PRD-253 | Как исполнить заданный интеграционный сценарий? | Runner; ChangeTwin должен подбирать версии и сценарии по MR/правилам |
| TestCulture PRD-065 | Какие тесты, планы и результаты зарегистрированы? | Источник тестов |
| TestAPI PRD-067 | Соблюдён ли API-контракт? | Исполнитель проверок совместимости, не замена бизнес-инвариантов |
| Autotest PRD-071 | Работает ли пользовательский сценарий? | Переиспользование управляемых E2E шагов |
| TDM PRD-061 | Как получить испытательные данные? | Переиспользовать синтетические данные |
| GigaCode PRD-077 | Как помочь разработчику анализировать/писать код и тесты? | Возможный помощник; не обязательный механизм |
| Внутренняя автоматизация QG Pangolin PRD-425 | Как автоматизировать проверки обновления, отката и конфигураций? | Подтверждает наличие проблемы и риск дублирования; обследовать перед пилотом |

## Международные аналоги
| Решение | Документированные/известные возможности | Что требует сравнения |
|---|---|---|
| Pact Broker | Совместимость с фактически развёрнутыми версиями | Не объявлять матрицу совместимости новизной; проверить переходы с сохраняемым состоянием |
| Tricentis SeaLights / SAP Change Impact Analysis | Отбор тестов и влияние на бизнес-процессы | Отличие от selection и business process impact |
| Antithesis | Детерминированное испытание распределённых систем, свойства, Test Composer, автоматизированные PR workflows | Очень близкий аналог; не утверждать, что не умеет тестировать обновления или PR. Проверить преимущество специализации и стоимости |
| DUPTester/DUPChecker | Научные инструменты проверки обновления и форматов | Сравнить с автоматизированным поиском дефектов обновления |
| UpFuzz | Исследование тестирования совместимости состояния при обновлении | Сравнить область применимости и методы |
| Temporal | Версионирование активных workflow | Не объявлять pinning инновацией |
| Avito TaaS / Google continuous testing | Риск-ориентированные шлюзы, селективное тестирование | Не объявлять выбор тестов и экономию ресурсов новизной |
| AWS rollback safety | Двухфазные обновления и испытания смешанных версий | Не объявлять переходную совместимую версию новой технологией |

## Прямые источники
- DPM Quality Gates: https://platformv.sbertech.ru/docs/public/DPM/4.14.0/common/documents/user-guide-dpms_qgms/sections-qg.html
- DPM/PipeWork: https://platformv.sbertech.ru/docs/public/DPM/2.18.0/DPMS/2.18.0/documents/developer-guide/instructions.html
- SyTester сценарии: https://platformv.sbertech.ru/docs/public/SEI/3.11/SYTE/3.11/documents/operators-guide/testconfiguration.html
- SyTester сценарии применения: https://platformv.sbertech.ru/docs/public/SEI/5.9.0/common/documents/about/use-cases.html
- CodeScanner: https://platformv.sbertech.ru/docs/public/SCA/3.9.0/common/documents/about/objective.html
- Architect: https://platformv.sbertech.ru/docs/public/ART/1.8.0/common/documents/about/index.html
- Architect Hub: https://sbertech.ru/documents/platform-v-works-architect-hub/1.0.0
- SynAI: https://platformv.sbertech.ru/products/oblachnaya-infrastruktura/syn-ai
- GitVerse: https://platformv.sbertech.ru/docs/public/GIT/
- TestCulture: https://platformv.sbertech.ru/products/other/works-test-culture
- Autotest: https://platformv.sbertech.ru/products/other/works-autotest-tools
- TDM: https://platformv.sbertech.ru/products/instrumenty-razrabotki-works/works-test-data-management
- TestAPI: https://platformv.sbertech.ru/blog/produkty-platform-v-works-ot-sber-teh-v-reestre-rossijskogo-po
- GigaCode: https://platformv.sbertech.ru/docs/public/GIT/3.0.0/common/documents/user-guide-gitverse/ai-assistant-gigacode/features/codechat.html
- Pangolin QA: https://platformv.sbertech.ru/blog/ot-rutiny-k-effektivnosti-kak-qa-inzhener-mozhet-izmenit-reliznyj-proczess-v-bolshoj-komande
- Pact: https://docs.pact.io/pact_broker/can_i_deploy
- SeaLights: https://docs.sealights.co/sup/test-impact-analysis
- SAP: https://help.sap.com/docs/SAP_CHANGE_IMPACT_ANALYSIS_BY_TRICENTIS
- Antithesis: https://antithesis.com/docs/product/writing_tests/ ; https://antithesis.com/docs/product/writing_tests/test_templates/test_composer_reference/ ; https://antithesis.com/docs/release_notes/
- Temporal: https://docs.temporal.io/develop/go/workflows/versioning
- AvitoTech TaaS: https://habr.com/ru/companies/avito/articles/835060/
- AvitoTech platform: https://habr.com/ru/companies/avito/articles/762160/
- Google: https://research.google/pubs/taming-google-scale-continuous-testing/
- AWS: https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/
- Zhang et al., SOSP 2021: https://doi.org/10.1145/3477132.3483577 (123 исследованных сбоев, не частота сбоев всех релизов)
- UpFuzz: https://www.usenix.org/conference/nsdi26/presentation/han
- Microservice API Evolution in Practice: https://doi.org/10.1016/j.jss.2024.112110
- Consistent Updates for Scalable Microservices: https://arxiv.org/abs/2508.04829 (препринт)
- Archi User Guide: https://www.archimatetool.com/downloads/archi/Archi%20User%20Guide.pdf (View References; сверить версию локальной установки)
- The Open Group ArchiMate: https://www.opengroup.org/archimate-forum/archimate-overview

## Формулировка для защиты
DPM управляет конвейером и флагами QG; SyTester выполняет описанный тест; Architect даёт сведения о зависимостях. Предлагаемый модуль определяет, какие переходные испытания необходимы для конкретного изменения, композирует их из зарегистрированных шагов и правил, ограничивает бюджет и передаёт объяснимый результат в существующие инструменты. Это проектное отличие, не заявление о мировой уникальности. Проверка ближайших аналогов и готовности платить — обязательное условие коммерциализации.
