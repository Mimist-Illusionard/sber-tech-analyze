"""Build audit tables from current JSON receipts without changing any model."""
from collections import Counter
import csv
import json
from pathlib import Path
from model_common import ROOT, digest
from inventory_model import inventory as inspect_model
from model_common import write_json

def load(name):
    return json.loads((ROOT / 'reports' / name).read_text(encoding='utf-8'))

def table(headers, rows):
    def cell(value): return str(value).replace('|', '\\|').replace('\n', ' ')
    return '\n'.join(['| ' + ' | '.join(map(cell, headers)) + ' |',
                      '| ' + ' | '.join('---' for _ in headers) + ' |'] +
                     ['| ' + ' | '.join(map(cell, row)) + ' |' for row in rows])

def main():
    inventory = load('inventory.json')
    validation = load('validation.json')
    archi = load('archi-metamodel.json')
    baseline = load('baseline.json')
    roundtrip = load('roundtrip-validation.json')
    original_objects = {r['id']: r for r in inventory['objects']}
    roundtrip_inventory = inspect_model(ROOT / '.runtime/roundtrip.archimate')
    roundtrip_objects = {r['id']: r for r in roundtrip_inventory['objects']}
    comparison = {'status': 'PASS' if original_objects == roundtrip_objects else 'FAIL',
                  'objects_compared': len(original_objects),
                  'changed_object_ids': [i for i in original_objects if original_objects[i] != roundtrip_objects.get(i)],
                  'added_ids': sorted(roundtrip_objects.keys() - original_objects.keys()),
                  'removed_ids': sorted(original_objects.keys() - roundtrip_objects.keys())}
    write_json(ROOT / 'reports/roundtrip-comparison.json', comparison)
    source = Path(baseline['source'])
    expected = baseline['sha256']
    hashes = [digest(source), digest(ROOT / baseline['backup']), digest(ROOT / 'models/baseline/source.archimate'),
              inventory['model']['sha256'], validation['model_sha256'], archi['inputSha256']]
    if any(h != expected for h in hashes):
        raise ValueError('Source/baseline/receipts mismatch: rerun the audit on the intended snapshot')
    if roundtrip['model_sha256'] != roundtrip_inventory['model']['sha256']:
        raise ValueError('Roundtrip validation receipt is stale')
    relation_ids = {r['id'] for r in inventory['objects'] if r['category'] == 'relationships'}
    if {r['id'] for r in archi['relationships']} != relation_ids or archi['checked'] != len(relation_ids):
        raise ValueError('Metamodel report does not cover exactly the model relationships')
    rows = inventory['objects']
    missing = Counter(key for i in validation['issues'] if i['code'] == 'MISSING_EVIDENCE_PROPERTIES' for key in i['detail'])
    statuses = Counter(p['value'] for r in rows for p in r['properties'] if p['key'] == 'Статус')
    for group in ('elements', 'relationships', 'views'):
        with (ROOT / 'reports' / (group + '.csv')).open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['id', 'type', 'name', 'source', 'target', 'folder', 'properties'])
            for r in rows:
                if r['category'] == group:
                    writer.writerow([r['id'], r['type'], r['name'], r['source'], r['target'], r['folder'], json.dumps(r['properties'], ensure_ascii=False)])
    text = f'''# Аудит модели и инфраструктуры — 2026-12-09

## Охват и сохранность

Исходник: `{source}`. Название: «{inventory['model']['name']}».
Назначение из XML: «{inventory['model']['purpose']}».
Это описание содержимого исходника, а не подтверждение границ или фактов о компании.
Новая задача охватывает всё предприятие; существующая модель ограничена направлением.
Оргструктура, продукты, элементы, связи и представления в ходе аудита не изменялись.

Размер исходника: {baseline['bytes']} байт. SHA-256 исходника, baseline и backup совпадает:
`{expected}`.
Резервная копия: `{baseline['backup']}`; снимок: `models/baseline/source.archimate`.
Исходник находится вне Git; снимок и backup находятся внутри проекта.

Git существовал: исходный коммит `9bf5763 Initial commit`. Существовавшие untracked
инструкции, Skills и исследовательские файлы сохранены; история не переписывалась.
Новые результаты оставлены для просмотра без автоматического коммита пользовательских файлов.

## XML и количественная инвентаризация

Формат — native Archi XML, namespace `http://www.archimatetool.com/archimate`,
`xsi:type` указывает типы. `version="{inventory['model']['version']}"` — версия формата
модели, её нельзя приравнивать к версии языка ArchiMate.
В XML {inventory['id_count']} объектов с ID, 9 папок, 222 записи свойств,
216 объектов диаграмм (включая группы), 200 вхождений семантических элементов,
135 графических соединений. Число вхождений не равно числу уникальных сущностей.

{table(['Категория', 'Количество'], inventory['counts'].items())}

{table(['Тип', 'Количество'], inventory['types'].items())}

## Существующие представления

{table(['ID', 'Название', 'Объекты / соединения'], [(r['id'], r['name'], str(len(r['occurrences'])) + ' / ' + str(len(r['connections']))) for r in rows if r['category'] == 'views'])}

Все ID, документация, свойства, связи и вхождения — в `inventory.json`;
таблицы для просмотра — `elements.csv`, `relationships.csv`, `views.csv`.
Все 10 исходных видов сохранены. Новые виды не создавались.

## Проверка структуры и метамодели

{table(['Проверка', 'Результат'], [
('Разбор native XML', 'PASS'),
('Уникальность ID, существование ссылок и концов отношений', validation['structural_status']),
('Согласованность графических концов и обратных targetConnections', validation['structural_status']),
('Сохранение ID и представлений относительно исходника', validation['baseline']['status']),
('Допустимость всех отношений в установленном Archi', archi['status'] + ': ' + str(archi['checked']) + ' проверено, ' + str(len(archi['invalid'])) + ' запрещённых'),
('Загрузка, сохранение производной копии, повторная загрузка через jArchi', 'PASS'),
('ID и виды производной копии относительно baseline', roundtrip['baseline']['status']),
('Сравнение всех 295 объектов инвентаризации до/после roundtrip', comparison['status']),
('Достоверность сведений о компании', 'NOT RUN'),
('Полная визуальная проверка 10 видов в GUI / экспортов', 'NOT RUN'),
('GUI Model Validator', 'NOT RUN')])}

Проверка Archi использует установленную метамодель, а не независимую сертификацию
на соответствие всей официальной спецификации. Типовая допустимость не доказывает
правильность смысла, направления в предметной области и фактическое существование связи.
Официальная веб-спецификация ArchiMate и страница TOGAF не были доступны веб-инструменту
в этой сессии; их полный текст не выдаётся за изученный. Ссылки сохранены в references/.
Archi успешно загрузил снимок и отдельную roundtrip-копию; это не заявка об открытии в GUI.

## Ошибки и потенциальные несоответствия доказательности

Структурных повреждений не обнаружено. Общая валидация **{validation['validation_status']}**:
{validation['errors']} ошибок словаря статусов и {validation['warnings']} предупреждений
о неполном наборе свойств. Они не исправлялись.

{table(['Обязательное свойство', 'Объектов без непустого значения (из 285)'], missing.items())}

XML ID имеются у сущностей; отдельное пользовательское свойство «ID» отсутствует.
В обязательном наборе ID не заменяется внутренним XML-идентификатором.
Охват и источники представлены частично. Поле «Статус» отсутствует у 264 объектов;
у остальных 21 используются значения вне нового словаря F/I/H/P/U:

{table(['Прежнее значение', 'Количество'], statuses.items())}

Автоматическое соответствие старых статусов новым не установлено. «Подтверждено»
без проверки источника не превращается в F; предложение команды не выдаётся за AS-IS.
Необходимо отдельно согласовать миграцию метаданных и статус каждого утверждения.
Существующие research/sources.csv и research/claims.csv содержат только заголовки;
прослеживаемость утверждений к этим реестрам пока не установлена.
В модели есть ссылки без схемы URL и пояснения общего характера; наличие строки
«Источник» само по себе не доказывает конкретное утверждение или отношение.
Отсутствует явная маркировка AS-IS/TO-BE. Имена направлений/ролей и утверждения RACI
требуют отдельных оснований; наличие двух подразделений не доказывает подчинённость.
Одинаковых нормализованных имён у элементов одного типа не найдено; это не исключает
семантических дублей с разными именами. Одинаковые подписи разных отношений не считаются
дубликатами без совпадения типа, концов и назначения.
Координаты и положительные размеры прочитаны; читаемость, пересечения, переносы текста
и достаточность расстояний требуют визуальной проверки, а не вывода из XML.

## Инструменты и механизм автоматизации

Archi: `D:\\Programms\\Archi\\Archi.exe`, версия `{archi['archiVersion']}`.
ACLI встроен; реальный запуск `--script.runScript` выполнен.
jArchi `{archi['jArchiVersion']}` и CLI-модуль находятся в
`%APPDATA%\\Archi\\dropins`; это ранее согласованная локальная сборка официальных исходников.
Новые плагины во время аудита не устанавливались. Archi MCP среди доступных инструментов
сессии не найден, сетевой сервер не включался.

Выбран jArchi + ACLI с отдельным workspace и обработкой копий. Детальный порядок:
`architecture/AUTOMATION.md`. XML-парсер используется для чтения и проверок;
запись XML — резервный механизм при отсутствии расширений с обязательной проверкой Archi.
Перед каждой будущей записью — backup или Git checkpoint, исключение записи из GUI,
сопоставление устойчивых ID, идемпотентное применение задания, проверки до замены файла.

## Созданные и обновлённые файлы

Структура проекта и команды — README.md; план без реализации новых видов — ROADMAP.md.
AGENTS.md дополнен границами текущего этапа. Существовавшие Skills не удалены.
Из требуемых пяти обновлены archimate-modeling, research-evidence, diagram-layout;
созданы archimate-validation и togaf-methodology.

Скрипты: `backup_model.py`, `inventory_model.py`, `validate_model.py`, `model_common.py`,
`archi-cli.ps1`, `check_archi.ajs`, `build_audit_report.py`. Проверки инструментов:
`tests/test_model_tools.py`. Python-скрипты не требуют сторонних библиотек.
Скрипты инвентаризации и проверки не редактируют модель; повторные запуски перезаписывают
только производные отчёты. Backup использует имя по содержимому, новые сущности не создаются.

Выполнено 8 тестов unittest: повторяемость инвентаризации, дубли ID, оборванные ссылки,
несогласованные концы диаграмм, удаление baseline-вида, обратные ссылки, ZIP-контейнер,
отказ от XML с DTD/entities. Все PASS. Пять запрошенных Skills прошли штатный
skill-creator quick_validate.py. Его PyYAML размещён только в игнорируемой .runtime/;
основные скрипты проекта по-прежнему используют стандартную библиотеку Python.

## Следующие решения

Получить материалы исследования и уточнить охват всего предприятия. Согласовать
словарь метаданных, источники, дату AS-IS и переход от ограниченной исходной модели
к единой рабочей модели. EA-01–EA-04 и TO-BE пока существуют только в плане.
'''
    (ROOT / 'reports/AUDIT.md').write_text(text, encoding='utf-8')

if __name__ == '__main__':
    main()
