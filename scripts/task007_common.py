"""Deterministic, lossless TASK-007 ingestion utilities. No Archi writes."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'architecture/products'
SNAP = ROOT/'backups/task-007-before'
REPORTS = ROOT/'reports/task-007'
PACKETS = ['TASK-007-materials'] + ['TASK-007-deep-'+s for s in
    ['works','ai','data','synapse','security','infra','lowcode','oss-distribution','internal']]
STATUSES = {'F','I','H','P','U'}

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def relative(path): return Path(path).relative_to(ROOT).as_posix()
def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader=csv.DictReader(f); data=list(reader)
        if None in (reader.fieldnames or []) or any(None in r for r in data):
            raise ValueError('Malformed CSV '+str(path))
        return reader.fieldnames or [], data
def records(path): return read_csv(path)[1]
def csv_data(data, fields=None):
    if fields is None: fields=list(dict.fromkeys(k for r in data for k in r))
    f=io.StringIO(newline='');w=csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
    w.writeheader();w.writerows([{k:r.get(k,'') for k in fields} for r in data])
    return f.getvalue().encode('utf-8-sig')
def json_data(data):return (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def save(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    raw=data if isinstance(data,bytes) else data.encode('utf-8')
    if not path.exists() or path.read_bytes()!=raw:path.write_bytes(raw)
def save_json(path,data):save(path,json_data(data))
def load_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def tokens(value):return set(filter(None,re.split(r'[;,\s]+',value)))
def canonical(url):return url.rstrip('/')
def unique(data,key):
    ids=[r[key] for r in data]
    if not all(ids) or len(set(ids))!=len(ids):raise ValueError('Duplicate/empty '+key)
def collect():
    tables={};markdown={};counts=[]
    for package in PACKETS:
        folder=ROOT/'tasks'/package; files=sorted(p for p in folder.rglob('*') if p.is_file())
        counts.append({'package':package,'files':len(files),
            'cards':len(list((folder/'comparisons').glob('*.md')))})
        for path in files:
            if path.suffix=='.csv':
                for n,row in enumerate(records(path),2):
                    tables.setdefault(path.name,[]).append({'origin_file':relative(path),'origin_row':str(n),**row})
            elif path.suffix=='.md':markdown[relative(path)]=path.read_text(encoding='utf-8-sig')
            elif path.suffix=='.txt':path.read_text(encoding='utf-8-sig')
    return tables,markdown,counts

def scoped_map(row,mapping):
    """Change only explicit source-reference columns; prose and original rows stay archived."""
    row=dict(row)
    if 'source_id' in row: row['source_id']=mapping.get(row['source_id'],row['source_id'])
    if 'source_ids' in row:
        row['source_ids']=re.sub(r'S-\d+',lambda m:mapping.get(m[0],m[0]),row['source_ids'])
    return row

def classification(kind):
    """Conservative analytical grouping of supplied kinds, never a sales assertion."""
    k=kind.casefold()
    if 'истор' in k:return 'historical'
    if 'юридич' in k:return 'legal_record'
    if 'внутрен' in k or 'заказная' in k or 'инсталляц' in k or 'клиентский сервис' in k:return 'internal_or_customer_system'
    if 'сторон' in k or 'внешн' in k:return 'external_technology_or_offer'
    if 'услуг' in k:return 'service'
    if 'семейство' in k:return 'family'
    if 'sdk' in k:return 'sdk'
    if 'библиотек' in k or 'bom' in k or 'пакет' in k:return 'library_or_package'
    if 'открыт' in k or 'репозитор' in k:return 'open_source_or_repository'
    if 'редакц' in k or 'поставк' in k or 'тариф' in k or 'клиентск' in k or 'плагин' in k:return 'edition_or_client'
    if any(w in k for w in ['компонент','модул','функц','утилит','механизм','паттерн','инструмент/','mcp','витрина','агент','образ','интерфейс']):return 'component_or_feature'
    return 'product_or_offer_candidate'
