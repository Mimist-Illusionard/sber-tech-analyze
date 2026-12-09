"""Inventory native Archi objects, IDs, properties and view occurrences without writing the model."""
import argparse
from collections import Counter
from pathlib import Path
from model_common import ROOT, category, concepts, default_model, digest, kind, properties, read_model, write_json

def inventory(path):
    root = read_model(path)
    parents = {c: p for p in root.iter() for c in p}
    records = []
    for e in concepts(root):
        record = {'id': e.get('id'), 'type': kind(e), 'name': e.get('name', ''),
                  'category': category(e), 'source': e.get('source'), 'target': e.get('target'),
                  'properties': properties(e), 'documentation': e.findtext('documentation', '')}
        folders, current = [], parents.get(e)
        while current is not None:
            if current.tag == 'folder': folders.insert(0, current.get('name', ''))
            current = parents.get(current)
        record['folder'] = '/'.join(folders)
        if category(e) == 'views':
            record['occurrences'] = [{'id': x.get('id'), 'type': kind(x), 'element': x.get('archimateElement'),
                                      'model': x.get('model'), 'bounds': x.find('bounds').attrib if x.find('bounds') is not None else None}
                                     for x in e.iter('child')]
            record['connections'] = [dict(x.attrib) for x in e.iter('sourceConnection')]
        records.append(record)
    return {'model': {'path': str(Path(path).resolve()), 'sha256': digest(path), **root.attrib,
                      'purpose': root.findtext('purpose', ''), 'properties': properties(root)},
            'counts': dict(Counter(r['category'] for r in records)),
            'types': dict(sorted(Counter(r['type'] for r in records).items())),
            'xml_tags': dict(Counter(e.tag for e in root.iter())),
            'id_count': sum('id' in e.attrib for e in root.iter()),
            'property_keys': dict(Counter(p.get('key') for p in root.iter('property'))),
            'folders': [dict(e.attrib) for e in root.iter('folder')], 'objects': records}

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', nargs='?', type=Path, default=default_model())
    p.add_argument('--output', type=Path, default=ROOT / 'reports/inventory.json')
    a = p.parse_args()
    result = inventory(a.model)
    write_json(a.output, result)
    print(result['counts'])
