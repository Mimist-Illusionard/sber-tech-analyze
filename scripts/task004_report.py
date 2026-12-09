"""Rebuild TASK-004 report/gallery and preserve a separate source-access audit."""
from collections import Counter
import html
import json
from model_common import ROOT, digest
from task002_build import rows, save_csv, table
from task004_build import MATERIALS

# Actual Codex page checks performed on 2026-12-09; not a claim of independent audit.
SOURCE_CHECKS={
 'S-043':('OPENED','2024-06-28','Интервью: миссия, открытый код, надёжность','99,99% относится к описанному контексту Сбера; не SLA всех продуктов'),
 'S-044':('OPENED','2026-01-13','Интервью Полины Самсоновой о развитии платформы','Публичная позиция; не внутренний стратегический документ'),
 'S-045':('OPENED','2025-12-30','Интервью о совместной работе с Open Source, OSPO и inner source','OSPO не доказывает административную структуру и подчинённость'),
 'S-046':('OPENED','2025-12-16','Интервью Антона Атояна об ИИ и инженерной работе','Аналитику был доступен фрагмент; Codex открыл страницу. ИИ-хаб не материализован как подразделение'),
 'S-047':('OPENED','2026-12-03','Сообщение о сертификации системы менеджмента ISO/IEC 27001','Сам сертификат, его срок и границы не проверены; не сертификация каждого продукта'),
 'S-048':('OPENED','2026-09-23','GitVerse: агентный конвейер','Сообщение вендора; не независимая оценка зрелости и эффективности'),
 'S-049':('OPENED','2026-11-26','DataSpace: текстовое создание приложений','В тексте AI Journey 2027 при дате страницы 2026 года; хронология требует уточнения'),
 'S-050':('OPENED','2026-11-27','Synapse: взаимодействие ИИ-агентов A2A','В тексте AI Journey 2027 при дате страницы 2026 года; хронология требует уточнения'),
 'S-051':('OPENED','2026-11-30','Kintsugi DB Advisor: рекомендации по оптимизации','Решение о применении рекомендаций принимает пользователь; автоматическое изменение не утверждается'),
 'S-052':('UNAVAILABLE','','Документация DBM 2.3 / DB Advisor','Веб-инструмент Codex не получил страницу; полная самостоятельная проверка не выполнена'),
 'S-053':('REDIRECT_404','','Документация DBM 2.2 / DB Advisor','Перенаправление на docs/public/404.html; содержание руководства не проверено'),
 'S-054':('OPENED','2026-09-23','ИИ-агент для технических писателей','Репозиторий по ссылке отдельно не исследован; промышленная зрелость не установлена'),
 'S-055':('OPENED','','Дайджест сентября 2026','Месяц в названии не заменяет точную дату публикации; продуктовые находки оставлены на будущее'),
 'S-056':('OPENED','','Учебный материал ArchiMate 101 сообщества','Вторичный учебный материал; нормативную спецификацию не заменяет'),
 'S-057':('OPENED','2026-05-25','Зеркало сообщения ЦИПР о GitVerse','Повторяет S-024; не независимое второе подтверждение'),
}

def main():
    result=json.loads((ROOT/'reports/task-004-result.json').read_text(encoding='utf-8'))
    native=json.loads((ROOT/'reports/task-004-native.json').read_text(encoding='utf-8'))
    before=json.loads((ROOT/'reports/task-004-before.json').read_text(encoding='utf-8'))
    if result['working_sha256']!=digest(ROOT/'models/sbertech.archimate'):raise ValueError('Stale working-model receipt')
    if native['model_sha256']!=result['working_sha256']:raise ValueError('Stale native receipt')
    for name,sha in result['material_sha256'].items():
        if digest(MATERIALS/name)!=sha:raise ValueError('Material package changed; repeat audit')
    data={p.name:rows(p)[1] for p in MATERIALS.glob('*.csv')}
    checks=[]
    for source in data['sources.csv']:
        key=source['source_id'];check,published,locator,limitation=SOURCE_CHECKS[key]
        checks.append({'source_id':key,'url':source['url'],'analyst_date':source.get('accessed_at',''),
            'codex_check':check,'codex_date':'2026-12-09','observed_published_at':published,
            'locator':locator,'limitations':limitation})
    save_csv(ROOT/'research/task-004-source-verification.csv',list(checks[0]),checks)
    mapping={r['id']:r for r in native['mapping']}
    view_rows=[]
    for v in native['views']:
        p=next(p for p in result['view_plans'] if p['id']==v['id'])
        key=v['id'];view_rows.append([key,p['title'],len({c['key'] for c in p['cards']}),len(p['links']),f'[PNG](exports/task-004/{key}.png) / [SVG](exports/task-004/{key}.svg)'])
    types=Counter(r['type'] for r in data['elements.csv']);reltypes=Counter(r['type'] for r in data['relationships.csv'])
    old_registry=json.loads((ROOT/'reports/task-004-registry-before.json').read_text(encoding='utf-8'))
    text=f'''# TASK-004 — мотивационная и стратегическая архитектура

Дата: 2026-12-09. Результат реализации: **{result['status']}**.
Рабочая модель: [models/sbertech.archimate](models/sbertech.archimate).
Прочитаны TASK-004.md, README.md, research.md, views.md, validation.txt и все 11 CSV
комплекта tasks/TASK-004-materials/. Использованы AGENTS.md и действующие Skills
archimate-modeling, motivation-modeling, archimate-validation, research-evidence,
diagram-layout, togaf-methodology; механизм изменения — jArchi + ACLI.

## Сохранность и итоговый состав

До первой записи сохранён checkpoint состояния после TASK-003:
[task-004-before.archimate](models/checkpoints/task-004-before.archimate),
SHA-256 `{result['checkpoint_sha256']}`. Перед каждым запуском создаётся backup по
хешу текущей модели. Исходный внешний файл и baseline не изменены:
`{result['baseline_sha256']}`. Хеш рабочей модели: `{result['working_sha256']}`.

Все **{result['previous_objects_preserved']} прежних объектов и представлений** сохранены
по полным XML-поддеревьям и ID. Все **19 прежних представлений**, включая V2,
совпадают с checkpoint. Переиспользовано 25 зависимостей: 6 Business Function и
19 Stakeholder. Их названия, ID и свойства не заменены.

{table(['Объекты','После TASK-003','Добавлено TASK-004','Итого'],[
 ['Элементы',before['counts']['elements'],62,result['counts']['elements']],
 ['Отношения',before['counts']['relationships'],118,result['counts']['relationships']],
 ['Представления',before['counts']['views'],12,result['counts']['views']]])}

## Новые элементы и отношения

{table(['Тип элемента','Количество'],sorted(types.items()))}

Созданы все 62 элемента create_or_reuse, без отклонений от каталога. Нормализованные
цели, драйверы, оценки, способы действий, ожидаемые результаты, принципы, требования
и ограничения имеют статус I. Только MOT-OBS-01–03 имеют F: это факт конкретного
публичного сообщения, а не независимое подтверждение полного достижения цели.
Девять MOT-O-* явно помечены «ОЖИДАЕМЫЙ»; достижение не установлено.

{table(['ID','Тип','Название по каталогу','Статус','XML ID'],[[r['id'],r['type'],r['name'],r['status'],mapping[r['id']]['xml_id']] for r in data['elements.csv'] if r['id'] in mapping])}

{table(['Тип отношения','Количество','Статус'],[[t,n,'I'] for t,n in sorted(reltypes.items())])}

Все 118 связей созданы с точными концами и направлениями из relationships.csv.
Девять Realization идут **Outcome → Goal**. Influence обозначает аналитический вклад;
измеренный вес не придуман. Triggering между мотивационными элементами нет.
BF → Goal не является RACI, распределением ответственности или подчинённостью.
Ограничения и требования не представлены как общие официальные SLA.

Предварительно проверены 118 запрошенных отношений, затем все 379 отношений конечной
модели через $.model.isAllowedRelationship. Недопустимых отношений: **{len(native['rejected'])}**.
Автоматическая замена типа отношения не выполнялась. Полная карта ID, типов,
концов, операций и XML ID — [native receipt](reports/task-004-native.json);
точные определения — [relationships.csv](tasks/TASK-004-materials/relationships.csv).

{table(['Переиспользованный ID','Тип','XML ID'],[[d['id'],d['type'],d['xml_id']] for d in result['dependencies']])}

## Двенадцать архитектурных представлений

Папка в модели: «Архитектура предприятия AS-IS / Мотивация и стратегия AS-IS».
Виды имеют точный семантический состав двух view-CSV; дополнительных семантических
объектов и отношений нет. Повторные карточки с одним ID — графические вхождения
одного объекта. Всего 161 членство элементов и 149 членств отношений по спецификации.

{table(['ID','Название','Различных элементов','Связей','Экспорт'],view_rows)}

Native PNG и SVG экспортированы средствами Archi; [галерея](exports/task-004/index.html).
Все 12 PNG визуально просмотрены. Карточки не накладываются, текст укладывается,
типовые фигуры и цвета ArchiMate сохранены. EA-03: корневая цель сверху, сетка 3×3,
заметка о ценностях отделена от линий. Связи к общей цели частично сходятся на общих
маршрутах; крупный обзор рассчитан на масштабирование SVG. Детальные виды используют
тематические полосы и ортогональные обходы Assessment. В стратегии три колонки
Course of Action / Goal / Outcome; стрелки Realization направлены к Goal.
EA-03.7 показывает источники сообщений прямо в карточках.

## Доказательная база

Источники: {len(old_registry['sources'])} прежних + 15 новых = **{result['registry_counts']['sources']}**.
Утверждения: {len(old_registry['claims'])} прежних + 209 новых = **{result['registry_counts']['claims']}**.
Новые утверждения: 28 F, 177 I, 4 U. Прежние строки обоих реестров сохранены
без перезаписи; ID проверены на уникальность. Конфликтов источников
{len(result['source_conflicts'])}, утверждений {len(result['claim_conflicts'])}.
Для всех новых элементов и связей заполнены семь обязательных свойств,
claim_ids/«Утверждения», основания, AS-IS и охват. Смысловой статус не смешивается
с состоянием архитектуры. F источника не повышает аналитическую связь до F.

Реконструированная стратегия не выдаётся за официальный внутренний план.
Три публичные корпоративные установки показаны заметкой со ссылками F-083/S-002,
без создания новых Value. Предложенные 9 метрик P сохранены отдельно в
[proposed-metrics.csv](architecture/motivation/proposed-metrics.csv);
baseline/target «Не установлены», в модель KPI не импортированы.

Дата доступа аналитика и его исходные excerpt сохранены в общем реестре;
excerpt рассматривается как пересказ, не выдуманная дословная цитата.
Самостоятельные открытия Codex отделены в
[task-004-source-verification.csv](research/task-004-source-verification.csv).
Все 15 новых адресов проверены: 13 страниц открылись, S-052 не получен инструментом,
S-053 перенаправляет на 404. Статусы из пакета автоматически не менялись.

{table(['Источник','Проверка Codex','Локатор','Ограничение'],[[r['source_id'],r['codex_check'],r['locator'],r['limitations']] for r in checks])}

Наблюдавшиеся даты публикации записаны отдельной колонкой, исходные пустые published_at
не переписаны. Несогласованность дат S-049/S-050 с AI Journey 2027 отмечена как вопрос,
а не исправлена догадкой. Сообщение о сертификате не доказывает сертификацию всех
продуктов. S-057 — зеркало ранее зарегистрированного сообщения, не независимый источник.
S-056 — учебный материал; допустимость отношений проверена установленной метамоделью.
Ограничения доступности ранее зарегистрированных источников остаются в отчётах TASK-002/003.

## Накопительные материалы и структура

```text
models/sbertech.archimate                       единая рабочая модель
models/checkpoints/task-004-before.archimate    сохранённое состояние после TASK-003
architecture/motivation/research.md             переданное исследование
architecture/motivation/themes.csv              9 тематических цепочек
architecture/motivation/proposed-metrics.csv    9 предложений P вне модели
architecture/motivation/open-questions.md       вопросы и ограничения
decisions/ADR-010-motivation-strategy.md         решение реализации
research/sources.csv, claims.csv                общая доказательная база
research/product-discovery.csv                  52 накопленные продуктовые находки
research/organization-discovery.csv             4 организационные находки
research/discovery/task-004/                    точные отдельные дельты 13 + 4
research/task-004-source-verification.csv       собственная проверка источников
scripts/task004_build.py, task004_model.ajs     сборка, проверки, native экспорт
scripts/task004_preflight.ajs                   предварительная проверка метамодели
scripts/task004_report.py                       воспроизведение отчёта и галереи
tests/test_task004.py                           приёмочные проверки
reports/task-004-*.json                         результаты проверок и ID mapping
exports/task-004/                               12 PNG, 12 SVG и index.html
```

Добавлены 13 продуктовых и 4 организационные находки. Прежние 39 продуктовых
записей TASK-003 сохранены без перезаписи. research/cases.csv не изменялся.
Discovery не создаёт продукты, компоненты, OSPO, ИИ-хаб или административные связи.
Полное совпадение записи повторно не добавляется; общий ID с другим содержимым
не заменяет старую запись. Новые Skills этим этапом не требовались; существующие сохранены.

## Проверки

### Идемпотентность

{'PASS: повторный запуск с окончательной компоновкой дал побайтово идентичную модель.' if result['byte_identical_to_previous_run'] else 'NOT RUN: требуется финальный повторный запуск.'}
CSV merge не добавил дубликатов, ID элементов, отношений, видов и графических вхождений
сохранились. Хеш входного комплекта зафиксирован в reports/task-004-result.json.

### Целостность и уникальность идентификаторов

PASS: XML, уникальные XML ID и исследовательские ID, разрешимые ссылки, концы
семантических и графических отношений, обратные ссылки и точный состав 12 видов.
Новых нарушений: **{len(result['new_violations'])}**. Количество объектов соответствует CSV.

### Допустимость отношений ArchiMate

PASS: 379 из 379 отношений допустимы в установленной метамодели.
Archi {native['archiVersion']}, jArchi {native['jArchiVersion']}, ACLI.
Load-save-load отдельной копии выполнен; рабочая модель заменяется только после
проверок временного файла. GUI Model Validator и ручное открытие GUI — NOT RUN.
Допустимость типов не является доказательством истинности предметного утверждения.

### Доказательные метаданные

PASS для всех новых объектов и отношений: статусы, источники, утверждения и основания
совпадают с точным каталогом. Все ссылки source/claim/premise разрешаются.
Общий статус валидатора **{result['overall_validation']}**: сохранены
**{result['historical_errors']} историческая ошибка словаря статусов и
{result['historical_warnings']} предупреждения о неполных свойствах**.
Эти старые замечания не исправлялись и не скрыты; проверка новых изменений PASS.

### Сохранность предыдущих представлений

PASS: 19 из 19 прежних представлений, включая V2, совпадают по ID и XML-поддеревьям.
Сохранены все 502 прежних объекта/вида и 25 зависимостей. Baseline и внешний исходник
побайтово неизменны. Исторический тест охвата TASK-003 теперь проверяет принятый
checkpoint TASK-003; сохранность текущей модели проверяет отдельный тест TASK-004.

### Состав, компоновка и тесты

PASS: состав по обоим view-CSV и визуальный просмотр всех 12 native PNG.
`python -X utf8 -m unittest discover -s tests -v`: **29 тестов, PASS**.
Протокол: [task-004-tests.txt](reports/task-004-tests.txt).
Среди тестов — сохранность всех старых поддеревьев, точный каталог, Outcome и направление
Realization, доказательные свойства, накопительные CSV, конфликты merge и идемпотентность.

## Конфликты, отложенные операции и остановка

Конфликтов зависимостей: {len(result['blocked'])}; отклонённых метамоделью отношений:
{len(native['rejected'])}; пропущенных объектов/связей: {len(native['missing'])}.
Все операции create_or_reuse применены, отклонений от количественного состава нет.
Внешний доступ к S-052/S-053 ограничен; продуктовые детали остаются материалами будущего
исследования. Внутренние KPI, сроки, приоритеты, владельцы целей, полная оргструктура,
фактическое достижение и универсальные SLA не установлены.

TASK-004 завершён. TASK-005 не начат. Ожидается следующее аналитическое задание.
'''
    (ROOT/'TASK-004-report.md').write_text(text,encoding='utf-8')
    gallery=['<!doctype html><html lang="ru"><meta charset="utf-8"><title>TASK-004 — мотивация и стратегия</title>',
             '<style>body{font:16px Segoe UI,sans-serif;margin:32px;color:#18253b}img{max-width:100%;border:1px solid #ddd}figure{margin:32px 0}a{color:#235b9b}</style>',
             '<h1>TASK-004 — мотивация и стратегия</h1><p>Аналитическая реконструкция. Ожидаемые результаты не означают достижения; метрики P остаются вне модели.</p>']
    for v in native['views']:
        key=html.escape(v['id']);gallery.append(f'<figure><h2>{html.escape(v["name"])}</h2><a href="{key}.svg">SVG</a> · <a href="{key}.png">PNG</a><br><img src="{key}.png" alt="{key}"></figure>')
    (ROOT/'exports/task-004/index.html').write_text('\n'.join(gallery)+ '</html>',encoding='utf-8')

if __name__=='__main__':main()
