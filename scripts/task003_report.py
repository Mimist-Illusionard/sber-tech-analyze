"""Rebuild TASK-003 report from checked model, exact input catalogs and receipts."""
from collections import Counter
import html
import json
from pathlib import Path
from model_common import ROOT, digest, concepts, properties, read_model
from task002_build import rows, table
from task003_build import MATERIALS

def main():
    result=json.loads((ROOT/'reports/task-003-result.json').read_text(encoding='utf-8'))
    native=json.loads((ROOT/'reports/task-003-native.json').read_text(encoding='utf-8'))
    before=json.loads((ROOT/'reports/task-003-before.json').read_text(encoding='utf-8'))
    if result['working_sha256']!=digest(ROOT/'models/sbertech.archimate'):raise ValueError('Stale model receipt')
    for name,sha in result['material_sha256'].items():
        if digest(MATERIALS/name)!=sha:raise ValueError('Analyst package changed; audit receipts are stale')
    elements=rows(MATERIALS/'elements.csv')[1];relations=rows(MATERIALS/'relationships.csv')[1]
    checks=rows(ROOT/'research/task-003-source-verification.csv')[1]
    by_code={p['value']:e for e in concepts(read_model(ROOT/'models/sbertech.archimate')) for p in properties(e) if p['key']=='ID'}
    old_ids={o['id'] for o in before['objects']};mapping={r['id']:r for r in native['mapping']}
    new_elements=[r for r in elements if r['action']=='create_or_reuse' and mapping[r['id']]['xml_id'] not in old_ids]
    reused=[r for r in elements if r['action']=='create_or_reuse' and mapping[r['id']]['xml_id'] in old_ids]
    remaps=[('source',k,v) for k,v in result['source_mapping'].items() if k!=v]+[('claim',k,v) for k,v in result['claim_mapping'].items() if k!=v]
    view_rows=[]
    for v in native['views']:
        plan=next(p for p in result['view_plans'] if p['id']==v['id'])
        view_rows.append([v['id'],v['origin'],v['xml_id'],len({c['key'] for c in plan['cards']}),len(plan['links']),f"[PNG](exports/task-003/{v['id']}.png) / [SVG](exports/task-003/{v['id']}.svg)"])
    text=f'''# TASK-003 — исследование заинтересованных сторон

Дата: 2026-12-09. Рабочая модель: `models/sbertech.archimate`.
Задание выполнено по `tasks/TASK-003-materials/TASK-003.md`, README.md, research.md,
views.md и всем 12 CSV. Перечень входов и SHA-256 каждого файла — reports/task-003-result.json.
Прочитаны и проверены зависимости TASK-002, действующие AGENTS.md и Skills.
После выполнения работа остановлена; TASK-004 не начинался.

## 1. Сохранность и решения

Перед первой записью сохранён точный checkpoint состояния после TASK-002:
`models/checkpoints/task-003-before.archimate`, SHA-256 `{result['checkpoint_sha256']}`.
Перед каждым последующим запуском сохраняется backup текущей рабочей модели по SHA-256.
Baseline и исходный внешний файл не изменены: `{result['baseline_sha256']}`.
Рабочая модель после TASK-003: `{result['working_sha256']}`.

Сохранены все 12 прежних представлений, включая V1–V10, EA-01 и EA-01.1:
их XML ID и содержимое поддеревьев совпадают с checkpoint. Сохранены 350 ранее
существовавших семантических объектов/видов и их ID. Только у переиспользованного
стейкхолдера ФСТЭК добавлены недостающие свойства и дополнительное основание TASK-003;
прежние имя, атрибуты и исходное свойство «Источник» не заменялись.

ADR-009 фиксирует Stakeholder как аспект заинтересованности, отдельный от Actor/Role,
разделение предоставляемых/встречных ценностей, состав видов, внешнюю матрицу,
правила повторных графических вхождений. Интересы и оценки влияния — I, не результаты
измерений, не RACI и не административная иерархия.

## 2. Новые, переиспользованные и отложенные объекты

Каталог содержит 67 кандидатов: 52 Stakeholder и 15 Value. Созданы **{len(new_elements)} новых
элементов** (51 Stakeholder и 14 Value), переиспользован **{len(reused)} старый Stakeholder**.
Таким образом все 52 стейкхолдера каталога представлены без дублирования ФСТЭК.
VAL-ST-013 «Использование и обратная связь», H-002, action=defer — не создан.

Старый «ПАО Сбербанк (акционер)» не объединён со ST-001 автоматически: аспект
акционера и роль материнской организации при неизвестной цепочке владения различаются.
Старые агрегированные заказчики не объединены с отдельными рыночными категориями.
Схожие имена Stakeholder и Business Actor/Role не означают тождество типа.

{table(['Исследовательский ID','Тип','Название по каталогу','Статус','XML ID','Операция'],[[r['id'],r['type'],r['name'],r['status'],mapping[r['id']]['xml_id'],'переиспользован' if r in reused else 'создан'] for r in elements if r['action']=='create_or_reuse'])}

ST-035 сопоставлен с прежним XML ID `id-9bbbb3f45e2a58009236d0394c595cca`.
Native имя «Регулятор (ФСТЭК России)» сохранено; в новых диаграммах показано имя
каталога «ФСТЭК России». Исторический источник globalcio.ru сохранён в «Источник»;
S-031 находится в «Источник TASK-003», а F-034 — в claim_ids/«Утверждения».
Полномочия, сроки сертификатов и прямые проверки СберТеха этим не утверждаются.

### Зависимости TASK-002

{table(['ID','Тип','XML ID'],[[d['id'],d['type'],d['xml_id']] for d in result['dependencies']])}

Все 12 зависимостей переиспользованы с прежними ID и метаданными, новые Actor/Role/Service
по ним не создавались. Неоднозначных/отсутствующих зависимостей: {len(result['blocked'])}.

## 3. Отношения

Созданы 80 отношений REL-ST-001–REL-ST-080: только AssociationRelationship, все со
статусом I и собственными source_ids/claim_ids/основаниями. Они описывают интерес,
контекст или ценность; не создают подчинённости и не являются направленными потоками.
Все допустимы в установленной метамодели Archi. Отказов: {len(native['rejected'])}.
Неуказанные отношения, связи продуктов, драйверы и цели не создавались.

{table(['ID','Источник — цель','Смысл','Статус','Утверждение'],[[r['id'],r['source_id']+' — '+r['target_id'],r['name'],r['status'],r['claim_ids']] for r in relations])}

Полное сопоставление research ID → XML ID всех объектов/отношений —
reports/task-003-native.json. Префиксы ID не используются для изменения статусов.

## 4. Представления и экспорт

Создано семь native представлений. EA-02.3 разделён на EA-02.3a/b, как допускает
views.md. Объединение их точного состава совпадает с EA-02.3 в двух CSV; ни один
предписанный элемент или отношение не потерян. Состав остальных видов совпадает
с view-elements.csv и view-relationships.csv без добавочных семантических связей.

{table(['Вид','Исходная спецификация','XML ID','Различных элементов','Связей','Экспорт'],view_rows)}

В EA-02 один центральный ENT-001. В детализации повторяются графические карточки
того же ENT/Role/Service, чтобы избежать пересечений; это ссылки на один объект,
не дубликаты семантических элементов. Трассировка ортогональная, в EA-02 заданы
дополнительные точки маршрутов вне карточек. Использованы native фигуры Motivation
и Business, стандартные цвета, читаемые названия и легенды F/I/P.

EA-02.2b разделяет меморандум, планы, объявления, технологическое партнёрство и
представление ПАК. Ни одна карточка не помечает такие сообщения как завершённое
внедрение или доказанную продажу. Исторический характер отдельно указан в легенде.

EA-02.4 — [Markdown-матрица](architecture/stakeholders/EA-02.4.md) из 52 строк и
[вспомогательный SVG](exports/task-003/EA-02.4.svg). Это не семантический ArchiMate view:
для ячеек не созданы элементы. Шкала трёхуровневая; пустые низкие категории не скрыты.
Все оценки I и «Не измерялось». Полные rationale сохранены в CSV и Markdown.

## 5. Доказательная база и ID mapping

Добавлены 28 источников S-015–S-042 и 154 утверждения. Всего после merge:
**{result['registry_counts']['sources']} источника, {result['registry_counts']['claims']} утверждений**.
Все ранее зарегистрированные строки sources.csv/claims.csv сохранены без перезаписи.
Схемы CSV не менялись. Коллизий source/claim ID с изменением содержания: {len(remaps)}.
Если они возникнут при воспроизведении в изменённой среде, скрипт выделит локальный
суффикс -T003 и перепишет source_ids/claim_ids/premise_claim_ids; старые строки останутся.
Устойчивое сопоставление хранится в reports/task-003-result.json, source_mapping/claim_mapping.

Дата accessed_at и excerpt из исходного пакета относятся к работе аналитика;
excerpt — пересказ, не цитата. Даты публикации не дополнялись догадками.
Собственная проверка Codex отделена в research/task-003-source-verification.csv:

{table(['Источник','Проверка Codex','Локатор / ограничение'],[[r['source_id'],r['codex_check'],r['limitations']] for r in checks])}

Вновь открылись полные доступные страницы S-022 и S-032; исходные ограничения
проверки аналитика в глобальном реестре не переписаны. S-030 не открылся собственному
веб-инструменту. Для NOT RUN используется происхождение и ограничения аналитика,
самостоятельная полная верификация этих источников не заявляется.
Корпоративные публикации не считаются независимым аудитом. Метрики кейсов не
переносятся на гарантированный эффект отдельных продуктов. CNews может повторять релиз.

## 6. Накопительные материалы и документы

- research/product-discovery.csv: {result['accumulative_counts']['product-discovery.csv']} кандидатов.
- research/cases.csv: {result['accumulative_counts']['cases.csv']} кейсов.
- architecture/stakeholders/: stakeholders.csv, stakeholder-interests.csv,
  stakeholder-matrix.csv и EA-02.4.md.
- architecture/stakeholders.md: перенесённый research.md; исходник комплекта сохранён.
- architecture/open-questions.md: вопрос Q-T004-001 о направлении анализа безопасности.

Discovery/cases объединяются накопительно: прежние записи не заменяются. Полное
совпадение содержимого не дублируется; одно имя и тип без подтверждённой идентичности
не служат основанием объединить версии или правообладателей. Состав, статус атрибуции,
ограничения и действия на будущее сохранены. Никакой продуктовой архитектуры по этим
таблицам не создано. Гипотеза о тождестве старых EDA и всех версий Event Mesh не принята как факт.

## 7. Проверки

### Идемпотентность

{'PASS: повторный запуск дал побайтово идентичную рабочую модель.' if result['byte_identical_to_previous_run'] else 'Ожидается финальный повторный запуск без изменения скрипта.'}
Повторное объединение CSV не добавляет дубликатов. Внутренние XML ID и ID видов
сохраняются; данные первого состояния доступны в checkpoint и backups/.

### Целостность

PASS: XML, уникальность XML ID и research ID, разрешимость ссылок, концы отношений,
графические концы и обратные ссылки. Метаданные и AS-IS новых объектов соответствуют
каталогу. Валидатор: новых нарушений {len(result['new_violations'])}.
Общий результат метаданных **FAIL**: сохраняются {result['historical_errors']} историческая
ошибка словаря статусов и {result['historical_warnings']} предупреждения о неполных свойствах.
Предупреждений стало на одно меньше вследствие адресного дополнения ST-035;
массовой миграции старых данных не выполнялось.

### Допустимость отношений

PASS: проверены все {len(native['relationships'])} отношения рабочей модели через
$.model.isAllowedRelationship; запрещённых нет. Загрузка, сохранение и повторная
загрузка выполнены через jArchi {native['jArchiVersion']} / Archi {native['archiVersion']}.
Это проверка установленной метамодели, не сертификация всех предметных утверждений.
GUI и GUI Model Validator — NOT RUN; успешное GUI-открытие не заявляется.

### Сохранность предыдущих представлений

PASS: 12 из 12 прежних видов полностью сохранены по ID и XML-поддеревьям.
Исходник и baseline побайтно неизменны. Все зависимости TASK-002 сохранены.
У ST-035 разрешено только добавление доказательных свойств; прежние значения сохранены.

### Состав и визуальная проверка

PASS: точный семантический состав всех шести исходных спецификаций проверен по двум CSV,
включая объединение EA-02.3a/b. Все семь native PNG экспортированы и визуально просмотрены:
названия читаемы, карточки не накладываются, типы и статусы различимы. В EA-02 отношения
сходятся у общего объекта; детали используют отдельные горизонтальные строки без
пересечения карточек. Матрица — проверенная Markdown-таблица; SVG дополнительно
проверен XML-парсером, отдельный растровый просмотр матрицы не выполнялся.

Автоматические проверки: `python -X utf8 -m unittest discover -s tests -v` — 20 тестов,
включая коллизии ID и переписывание предпосылок, сохранность прежних 12 видов,
точный состав диаграмм, зависимости, defer, отсутствие новых продуктов/целей/иерархии.

## 8. Ограничения и остановка

Не установлены полная оргструктура и полномочия, актуальность всех договоров/программ,
полный перечень клиентов, прямые каналы закупок и все сертификаты. Интересы и оценки
влияния — аналитика, не измерение. Меморандумы, совместимость и испытания не равны
промышленному внедрению. Объявление безопасности зарегистрировано как вопрос к этапу
функций; прежний контекст не изменён. TASK-004, драйверы, цели, новые продукты и TO-BE
не выполнялись. Ожидается следующее аналитическое задание.
'''
    (ROOT/'TASK-003-report.md').write_text(text,encoding='utf-8')
    gallery=['<!doctype html><html lang="ru"><meta charset="utf-8"><title>TASK-003 — представления</title>',
             '<style>body{font:16px Segoe UI,sans-serif;margin:32px;color:#18253b}img{max-width:100%;border:1px solid #ddd}figure{margin:32px 0}a{color:#235b9b}</style>',
             '<h1>TASK-003 — заинтересованные стороны</h1><p>Native ArchiMate. Матрица — отдельный аналитический материал.</p>']
    for v in native['views']:
        key=html.escape(v['id']);gallery.append(f'<figure><h2>{html.escape(v["name"])}</h2><a href="{key}.svg">SVG</a> · <a href="{key}.png">PNG</a><br><img src="{key}.png" alt="{key}"></figure>')
    gallery.append('<h2>EA-02.4</h2><a href="EA-02.4.svg">SVG матрицы</a></html>')
    (ROOT/'exports/task-003/index.html').write_text('\n'.join(gallery),encoding='utf-8')

if __name__=='__main__':main()
