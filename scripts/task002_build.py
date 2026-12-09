"""Build approved TASK-002 rev2 through jArchi; Python 3.10+, no third-party packages.
Run from project root after prepare_task002.py. Never invokes preparation on an enriched model.
"""
import csv
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import uuid
from model_common import ROOT, REQUIRED, concepts, digest, properties, read_model, write_json
from backup_model import backup
from inventory_model import inventory
from validate_model import validate
from prepare_task002 import EXPECTED, normalized

MATERIALS = ROOT / 'tasks/TASK-002-materials'

def rows(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        return reader.fieldnames,list(reader)

def merge_plan(name,key):
    fields,incoming=rows(MATERIALS/name)
    existing_fields,existing=rows(ROOT/'research'/name)
    if fields!=existing_fields: raise ValueError('CSV schema mismatch '+name)
    def index(data):
        result={}
        for r in data:
            if not r[key] or r[key] in result: raise ValueError('Duplicate/empty ID '+name)
            result[r[key]]=r
        return result
    old=index(existing)
    for ident,row in index(incoming).items():
        if ident in old and old[ident]!=row: raise ValueError('Registry ID collision '+ident)
        old[ident]=row
    return fields,list(old.values())

def save_csv(path,fields,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(data)

def table(headers,data):
    esc=lambda s:str(s).replace('|','\\|').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+['| '+' | '.join(esc(x) for x in r)+' |' for r in data])

def documentation(elements,sources,claims):
    decisions={
        'ADR-003-unified-enterprise-model.md':('ADR-003 — Единая модель и граница предприятия','Рабочая модель models/sbertech.archimate охватывает всё юридическое лицо АО «СберТех». GRP-001 — Grouping, показывающий выбранную исследовательскую границу (P-001), а не административную единицу. Вложенность функций визуализирует охват и не создаёт отношений подчинённости. ПАО «Сбербанк» и внешние роли вне границы. Platform V и GitVerse внутри охвата; сторонние решения — в части распространения/использования. Основание: TASK-002 и ревизия 2; GRP-001 имеет статус P при состоянии AS-IS.'),
        'ADR-004-as-is-date.md':('ADR-004 — Срез AS-IS','Дата исследования: 2026-12-09, утверждение P-002. Она не гарантирует актуальность всех старых корпоративных сведений. Архитектура TO-BE не создаётся.'),
        'ADR-005-evidence-statuses.md':('ADR-005 — Статусы достоверности','F — подтверждённое конкретное утверждение; I — аналитический вывод; H — гипотеза; P — решение/предложение; U — не установлено. Префикс claim_id не кодирует статус: F-012 остаётся ID гипотезы H. P у GRP-001 означает решение моделирования, а не TO-BE.'),
        'ADR-006-relationship-evidence.md':('ADR-006 — Отдельные основания отношений','Статус сущности не переносится на все её отношения. Каждая новая связь имеет собственные source_ids, claim_ids, rationale и проверку метамодели. Association партнёрского канала ненаправленные и не являются последовательностью операций. REL-CH-005 имеет I, отражая специализацию роли.'),
        'ADR-007-legacy-metadata.md':('ADR-007 — Сохранение исторических метаданных','125 элементов, 160 отношений и 10 видов baseline сохраняются с ID и содержанием. Старые статусы не мигрируются. Общий FAIL по старому словарю не скрывается; отдельно требуется ноль новых нарушений. Старые проектные предложения не объявляются новыми подтверждёнными фактами AS-IS.'),
        'ADR-008-evidence-registry.md':('ADR-008 — Единый реестр источников и утверждений','research/sources.csv и research/claims.csv объединяются по устойчивому ID без изменения схем. При коллизии содержимого — отказ. research/source-verification.csv отделяет собственную проверку Codex от сведений аналитика. Excerpt — аналитический пересказ, не цитата; публикационная дата не подменяется датой приказа. Ссылки модели указывают source/claim ID; ADR — локальные основания методики.')}
    for name,(heading,body) in decisions.items():
        (ROOT/'decisions'/name).write_text('# '+heading+'\n\nСтатус: принято в рамках TASK-002, ревизия 2. Дата: 2026-12-09.\n\n'+body+'\n',encoding='utf-8')
    (ROOT/'architecture/scope.md').write_text('''# Границы исследования

Решения ADR-003 и ADR-004; утверждения P-001/P-002. Весь контур юридического лица
АО «СберТех», AS-IS 2026-12-09. Platform V и GitVerse включены. ПАО «Сбербанк»,
другие компании группы, клиенты, пользователи, партнёры, интеграторы, регуляторы
и образовательные организации рассматриваются как внешняя среда. Последние два
класса детализируются позднее. Внешние структуры внутри не проектируются.

Различаются собственные продукты, внутренние инструменты, распространение чужих решений,
услуги и компоненты. Полнота закрытого портфеля не доказана; 90+ не является пределом поиска.
F относится к конкретному утверждению, а не ко всем характеристикам объекта.
P означает также методологическое решение и совместим с AS-IS.

Исходная модель ограничена направлением интеграции и внедрения. V1–V10 сохранены
в отдельной папке без переноса их старых предположений в подтверждённый AS-IS.
Заказная разработка (F-012, статус H), BF-007, BS-006 и REL-EA-008 отложены.
Драйверы, цели, полная оргструктура и новые продукты исключены из TASK-002.
Основание: tasks/TASK-002-materials/scope-and-profile.md и реестры research/.
''',encoding='utf-8')
    (ROOT/'architecture/company-profile.md').write_text('''# Паспорт предприятия

Срез исследования: 2026-12-09 (P-002, ADR-004).

| Поле | Значение и основание |
| --- | --- |
| Юридическое лицо | АО «Сбербанк – Технологии», АО «СберТех»; F-001, S-001 п.1.4 / S-006 п.1.3 |
| ИНН / ОГРН | 7736632467 / 1117746533926; S-001 п.1.4, подробности юридической идентификации F-001 |
| Адрес | Москва, Новоданиловская наб., 10; S-001 п.1.4 |
| Основание | 2011; F-003, S-002/S-013 |
| Принадлежность к группе | Дочерняя компания группы Сбербанк; F-002, S-012–014 |
| Доля / непосредственный акционер | U-001: не установлены; цепочка владения не моделируется |

Самоописание масштаба: 4000+ сотрудников, 20+ городов, 90+ продуктов/решений
(S-002, раздел «СберТех в цифрах»; отдельная дата измерения не указана).
Эти показатели не используются для вывода о полноте структуры или портфеля.
Первичные сведения юридической идентификации: [S-001](https://sbertech.ru/policy/politika-konfidencialnosti).
Описание группы подтверждается [S-012](https://sbertech.ru/news/rossijskij-biznes-poluchil-dostup-k-subd-s-neogranichennoj-masshtabiruemostyu);
S-014 Codex не открыл, его проверка остаётся на стороне аналитика.
Реквизиты и показатели записаны как профиль, без создания дополнительных сущностей модели.
''',encoding='utf-8')
    business=[r for r in elements if r['id'].startswith(('BF-','BS-'))]
    (ROOT/'architecture/business-directions.md').write_text('# Направления и сервисы\n\nИсточник спецификации: TASK-002-materials, ревизия 2. F подтверждает указанное направление/предложение, но не наличие каждого возможного внутреннего процесса.\n\n'+table(['ID','Тип','Название','Статус','Утверждения','Источники','Действие'],[[r[k] for k in ('id','type','name','status','claim_ids','source_ids','action')] for r in business])+'\n\nBF-008/009 — аналитические функции I, не конкретные подразделения. F-012 имеет H, несмотря на префикс. BF-007/BS-006 не созданы. Сервисам BS-002–005 не добавлялись незаказанные отношения.\n',encoding='utf-8')
    (ROOT/'architecture/external-context.md').write_text('''# Внешний контекст и партнёрский канал

EXT-001 — ПАО «Сбербанк», F-002: связь группы без вывода о доле или непосредственном владении.
Корпоративный и государственный заказчики — категории контекстной модели I-003;
они не означают конкретные договоры. ROLE-003 — пользователь GitVerse (F-007);
ROLE-006 — технологический партнёр (F-021). Связи этих внешних ролей не придуманы.

Канал по [S-006](https://platformv.sbertech.ru/policy/partnership-offer), п.1.3–1.8,
2.2.3: предприятие исполняет роль вендора; дистрибьютор приобретает лицензии и права
на распространение услуг; авторизованный партнёр закупает лицензии через него;
клиенту предоставляются сублицензии и/или услуги. F-014/015/017/018/019.
Партнёр — специализированная роль интегратора после авторизации: I-004, F-023.
Это не два последовательных продавца. Ненаправленные Association отражают юридические
отношения и не задают порядок выполнения процесса. Программа не объявляется единственным каналом.

CT-001/002 — типовые договоры, не экземпляры конкретных сделок. BS-001 — лицензирование.
BO-001, BO-002, CT-003 показаны без неподтверждённых отношений (F-020).
АС «Личный кабинет клиента» — APP-001 (F-016, S-006 п.1.12), DO-001 — понятие
учётной записи (F-020, п.1.15); значения учётных данных не хранятся.

Сопоставление baseline: старый Actor «Группа Сбер (ПАО „Сбербанк“)» смешивает две границы;
он не объединяется с EXT-001. Actor направления не тождествен ENT-001. Старый Role
заказчика-владельца требований не тождествен клиенту программы. Старые бизнес-сервисы
направления шире/уже новых рыночных предложений, поэтому точное тождество не установлено.
Они сохранены с прежним охватом. Существующие Platform V/GitVerse не дублируются:
новый каталог содержит их функции, а не новые компоненты этих же платформ.
''',encoding='utf-8')

def main():
    merges={name:merge_plan(name,key) for name,key in [('sources.csv','source_id'),('claims.csv','claim_id')]}
    elements=rows(MATERIALS/'elements.csv')[1];relations=rows(MATERIALS/'relationships.csv')[1]
    source_ids={r['source_id'] for r in merges['sources.csv'][1]}
    claim_ids={r['claim_id'] for r in merges['claims.csv'][1]}
    for data in [elements,relations]:
        seen=set()
        for r in data:
            if r['id'] in seen: raise ValueError('Duplicate catalog ID')
            seen.add(r['id'])
            if not set(r['claim_ids'].split(';'))<=claim_ids: raise ValueError('Unknown claim '+r['id'])
            if not all(s in source_ids or s.startswith('ADR-') for s in r['source_ids'].split(';')): raise ValueError('Unknown source '+r['id'])
    working=ROOT/'models/sbertech.archimate';baseline=ROOT/'models/baseline/source.archimate'
    original=Path(json.loads((ROOT/'reports/baseline.json').read_text(encoding='utf-8'))['source'])
    if digest(baseline)!=EXPECTED or digest(original)!=EXPECTED: raise ValueError('Baseline/source changed')
    shell=shutil.which('pwsh') or shutil.which('powershell')
    gui=subprocess.run([shell,'-NoProfile','-Command',"Get-Process Archi -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -ExpandProperty MainWindowTitle"],capture_output=True,text=True)
    if gui.stdout.strip(): raise RuntimeError('Close Archi GUI before model writing: '+gui.stdout)
    before=digest(working);receipt=backup(working)
    stage_dir=ROOT/'.runtime'/('task002-'+uuid.uuid4().hex);stage_dir.mkdir()
    cfg={'input':str(working),'output':str(stage_dir/'model.archimate'),'export_dir':str(stage_dir),'receipt':str(stage_dir/'receipt.json'),'elements':elements,'relationships':relations}
    write_json(ROOT/'.runtime/task002-build.json',cfg)
    subprocess.run([shell,'-NoProfile','-File',str(ROOT/'scripts/archi-cli.ps1'),'--script.runScript',str(ROOT/'scripts/task002_model.ajs'),'--abortOnException'],check=True)
    native=json.loads(Path(cfg['receipt']).read_text(encoding='utf-8'))
    old={e.get('id'):normalized(e) for e in concepts(read_model(baseline))}
    new={e.get('id'):normalized(e) for e in concepts(read_model(cfg['output']))}
    if any(new.get(i)!=v for i,v in old.items()): raise ValueError('Legacy semantic object/view changed')
    checked=validate(cfg['output'],baseline)
    baseline_issues={json.dumps(i,sort_keys=True,ensure_ascii=False) for i in validate(baseline)['issues']}
    new_issues=[i for i in checked['issues'] if json.dumps(i,sort_keys=True,ensure_ascii=False) not in baseline_issues]
    if new_issues: raise ValueError('New validation violations: '+str(new_issues))
    inv=inventory(cfg['output']);by_code={}
    for obj in inv['objects']:
        props={p['key']:p['value'] for p in obj['properties']}
        code=props.get('ID')
        if code in by_code:raise ValueError('Duplicate research ID '+str(code))
        if code:by_code[code]=obj
    active=[r for r in elements+relations if r['action']!='defer']
    for r in active:
        obj=by_code[r['id']];props={p['key']:p['value'] for p in obj['properties']}
        if obj['type']!=r['type'] or any(not props.get(k) for k in REQUIRED): raise ValueError('New object metadata/type failure '+r['id'])
        if props['Статус']!=r['status'] or props['Состояние архитектуры']!='AS-IS':raise ValueError('Status/state mismatch')
    if any(r['id'] in by_code for r in elements+relations if r['action']=='defer'):raise ValueError('Deferred object materialized')
    if digest(working)!=before or digest(baseline)!=EXPECTED or digest(original)!=EXPECTED:raise ValueError('Concurrent model change')
    Path(cfg['output']).replace(working)
    for name,(fields,data) in merges.items():save_csv(ROOT/'research'/name,fields,data)
    export_dir=ROOT/'exports/task-002';export_dir.mkdir(parents=True,exist_ok=True)
    for p in native['exports']:shutil.copy2(p,export_dir/Path(p).name)
    documentation(elements,merges['sources.csv'][1],merges['claims.csv'][1])
    write_json(ROOT/'reports/task-002-working-inventory.json',inventory(working))
    write_json(ROOT/'reports/task-002-working-validation.json',checked)
    write_json(ROOT/'reports/task-002-native.json',native)
    result={'status':'PASS','baseline_sha256':EXPECTED,'working_sha256':digest(working),'input_backup':receipt,
            'counts':inv['counts'],'legacy_objects_preserved':len(old),'new_violations':new_issues,
            'overall_validation':checked['validation_status'],'historical_errors':checked['errors'],
            'byte_identical_to_previous_run':before==digest(working),'new_objects_verified':len(active),
            'sources':len(merges['sources.csv'][1]),'claims':len(merges['claims.csv'][1]),
            'deferred':[r['id'] for r in elements+relations if r['action']=='defer'],
            'material_sha256':{p.name:digest(p) for p in MATERIALS.iterdir() if p.is_file()}}
    write_json(ROOT/'reports/task-002-result.json',result)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
