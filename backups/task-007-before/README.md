# Архитектурная модель АО «СберТех»

Университетское исследование с Archi, ArchiMate и TOGAF. Первое задание принято
выполненным; основной приоритет — исследование продуктов для второго задания и
проектирование новых продуктов для третьего. Выполнен TASK-006 — инвентаризация первого
прохода: [отчёт](TASK-006-report.md), [единый каталог](architecture/products/README.md).
Рабочий файл — models/sbertech.archimate; исходник и baseline защищены от изменений.

Каталог содержит 179 исследовательских записей и 179 паспортов, сохранил 66 прежних
DISC-находок, 12 сравнительных материалов, 13 открытых вопросов тождества и очередь
индивидуальной проверки. Это не число самостоятельных коммерческих продуктов и не
завершённое исследование портфеля. Состояния initial/expanded_first_pass сохранены.
Повторная сборка: `python -X utf8 scripts/task006_build.py`; отчёт:
`python -X utf8 scripts/task006_report.py`; проверки:
`python -X utf8 -m unittest discover -s tests -v`. Скрипт не вызывает Archi/ACLI
и не записывает модель; закрывать GUI для продуктового реестра не требуется.
AGENTS.md, ROADMAP.md и Skill product-analysis отражают новые приоритеты и десять
критериев сравнения. TASK-007 не начат; дальнейшая работа ждёт аналитических материалов.

TASK-005: `python -X utf8 scripts/task005_build.py` при закрытом GUI Archi,
повторный запуск для идемпотентности, затем
`python -X utf8 -m unittest discover -s tests -v` и
`python -X utf8 scripts/task005_report.py`. Обзор экспортов —
[exports/task-005/index.html](exports/task-005/index.html).
Сохранён checkpoint models/checkpoints/task-005-before.archimate после TASK-004,
все прежние 31 представление защищены. Добавлены 21 подразделение, 24 роли,
98 отношений и 8 видов. Всего: 329 элементов, 477 отношений, 39 представлений.
12 связей H только в EA-04.7; должностные лица находятся в документации ролей.
Реестры — research/organization/, точные дельты — research/discovery/task-005/.
Источники: 83, утверждения: 590, продуктовые находки: 66. TASK-006 не начат.
Исторические тесты этапов проверяют их checkpoints; test_task005 проверяет текущую модель.
Новые скрипты используют существующие jArchi/ACLI. Собственная конфигурация CLI
.runtime/cli-configuration/ защищает обнаружение расширений от перезаписи GUI-профилем.

TASK-003 использует точные каталоги tasks/TASK-003-materials/ и реализуется при закрытом
GUI Archi командами `python -X utf8 scripts/task003_build.py` и
`python -X utf8 scripts/task003_report.py`. После завершения работа останавливается.
Checkpoint до задания — models/checkpoints/task-003-before.archimate; перед каждым
запуском делается backup. Старые виды проверяются на полное совпадение.
EA-02.3 разделён на a/b; EA-02.4 — внешняя аналитическая Markdown/SVG-матрица.
Экспорты и обзор: exports/task-003/index.html. Источники собственной проверки:
research/task-003-source-verification.csv. Кандидаты продуктов и кейсы остаются в research/.
Скрипты TASK-002/003/004 воспроизводят предыдущие этапы и не предназначены для повторного
применения поверх обогащённой модели TASK-005.

## Модель и результаты

Исходник расположен вне репозитория: `../AБ_ДЗ№4_Команда 6.archimate`.
В проекте сохранён точный снимок `models/baseline/source.archimate` и резервная копия
`backups/<sha256>.archimate`. Путь, размер и контрольная сумма записаны в
`reports/baseline.json`. Эти файлы не предназначены для редактирования.
Рабочая модель назначена явно в TASK-002. Прежние V1–V10 сохраняются в отдельной папке.

Полный отчёт — [reports/AUDIT.md](reports/AUDIT.md), план — [ROADMAP.md](ROADMAP.md),
правила — [AGENTS.md](AGENTS.md). Существующие research/, tasks/ и Skills сохранены.
TASK-002 реализован по tasks/TASK-002-materials, ревизия 2. При закрытом GUI Archi:
`python -X utf8 scripts/task002_build.py`, затем
`python -X utf8 scripts/task002_report.py`. Повторный запуск не создаёт дубликатов.
Скрипт делает backup и проверяет отдельный временный файл до замены рабочей модели.
`prepare_task002.py` используется только для первого организационного шага на
baseline: после обогащения модели повторно его запускать не нужно, он откажется от
публикации при наличии новых семантических объектов. Текущий источник редактирования —
models/sbertech.archimate; команды TASK-001 ниже проверяют исторический baseline.
Экспорты: exports/task-002/EA-01.png, EA-01.svg, EA-01.1.png, EA-01.1.svg.
research/source-verification.csv отделяет проверку аналитика от открытия страниц Codex.
README-kit.md описывает исторический стартовый комплект; актуальное состояние инструментов — в отчёте.

## Структура

```text
.agents/skills/          локальные специализированные инструкции
architecture/           правила будущей автоматизации (AUTOMATION.md)
backups/                резервные копии с SHA-256 в имени
models/baseline/        исходная модель без изменений
reports/                инвентаризация, валидация, отчёт и контрольные суммы
research/               существующие реестры источников и утверждений
references/             ссылки на стандарты и документацию
scripts/                воспроизводимые операции и проверки
tasks/                  задания
tests/                  проверки обнаружения повреждений на временных копиях
.runtime/               временные файлы CLI, исключены из Git
```

## Запуск из корня проекта

Требуются Python 3.10+ (без сторонних пакетов); для проверки метамодели — локальный
Archi и jArchi. Проверено с Archi 5.10 / jArchi 1.12.0.local на Windows.

```powershell
python -X utf8 scripts/backup_model.py '../AБ_ДЗ№4_Команда 6.archimate'
python -X utf8 scripts/inventory_model.py
python -X utf8 scripts/validate_model.py --baseline '../AБ_ДЗ№4_Команда 6.archimate'
.\scripts\archi-cli.ps1 --help
.\scripts\archi-cli.ps1 --script.runScript "$PWD\scripts\check_archi.ajs" --abortOnException
python -X utf8 scripts/validate_model.py .runtime/roundtrip.archimate --baseline models/baseline/source.archimate --output reports/roundtrip-validation.json
python -X utf8 scripts/build_audit_report.py
python -X utf8 -m unittest discover -s tests -v
```

`inventory_model.py` и `validate_model.py` принимают путь модели первым аргументом и
`--output <json>`; по умолчанию читают только baseline. Инвентаризация возвращает
отдельные элементы, отношения, виды, свойства, ID и все вхождения в диаграммы.
`backup_model.py` не перезаписывает существующую копию с тем же хешем.
`check_archi.ajs` проверяет все отношения baseline средствами Archi и сохраняет
отдельную производную `.runtime/roundtrip.archimate`, затем повторно загружает её.
Исходник и baseline не сохраняются через Archi. Повторный запуск не добавляет сущностей.

Валидатор: код 0 — нет ошибок (предупреждения возможны), 1 — найдены ошибки,
2 — ошибка входного файла/обработки. Текущий baseline возвращает **1 из-за 21 прежнего
значения статуса**, при этом структурная целостность PASS. Эти значения не исправляются
автоматически. Метамодель проверяется отдельно в `reports/archi-metamodel.json`;
Python-отчёт не выдаёт её за выполненную им проверку.

Папка установки CLI по умолчанию `D:\Programms\Archi`; для другого компьютера задайте
`ARCHI_HOME`. Плагины должны быть установлены в профиле текущего пользователя.
CLI использует штатную конфигурацию Archi и отдельный workspace `.runtime/cli-workspace`;
при ограничениях ОС может потребоваться разрешение на запись служебной конфигурации.
Скрипт не устанавливает расширения и не меняет системные политики.

## Git и безопасность

Репозиторий существовал до аудита; история сохранена. Не добавлять `.idea/` и `.runtime/`.
Никакие исходные пользовательские файлы не коммитятся автоматически. До будущей записи
создавайте backup или Git checkpoint и проверяйте, что GUI не изменяет тот же файл.
Источники и утверждения о компании пока не проверены; существующие CSV намеренно
оставлены без выдуманных фактов.
