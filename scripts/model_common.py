"""Read-only native Archi XML/ZIP support. Python 3.10+, standard library only."""
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
XSI = '{http://www.w3.org/2001/XMLSchema-instance}type'
REQUIRED = ('ID', 'Статус', 'Источник', 'Дата проверки', 'Основание', 'Состояние архитектуры', 'Охват')

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_model(path):
    path = Path(path)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            data = archive.read('model.xml')
    else:
        data = path.read_bytes()
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise ValueError('DTD/entities are not accepted')
    root = ET.fromstring(data)
    if root.tag != '{http://www.archimatetool.com/archimate}model':
        raise ValueError('Expected native Archi model, not Open Exchange XML')
    return root

def kind(node):
    return node.get(XSI, '').split(':')[-1]

def category(node):
    t = kind(node)
    if t.endswith('Relationship'):
        return 'relationships'
    if t.endswith('DiagramModel'):
        return 'views'
    return 'elements'

def concepts(root):
    return [e for e in root.iter('element')]

def properties(node):
    return [{'key': p.get('key', ''), 'value': p.get('value', '')} for p in node.findall('property')]

def default_model():
    return ROOT / 'models/baseline/source.archimate'

def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
