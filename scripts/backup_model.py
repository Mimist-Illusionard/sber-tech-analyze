"""Content-addressed immutable backup; never serializes the model XML."""
import argparse
from pathlib import Path
import json
from model_common import ROOT, digest, write_json

def backup(source):
    source = Path(source).resolve()
    data = source.read_bytes()
    import hashlib
    sha = hashlib.sha256(data).hexdigest()
    target = ROOT / 'backups' / (sha + '.archimate')
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with target.open('xb') as stream:
            stream.write(data)
    except FileExistsError:
        if target.read_bytes() != data:
            raise ValueError('Backup name collision or damaged backup')
    if digest(source) != sha:
        raise ValueError('Source changed during backup; retry after GUI editing stops')
    return {'source': str(source), 'sha256': sha, 'bytes': len(data), 'backup': str(target.relative_to(ROOT))}

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', type=Path)
    p.add_argument('--record', type=Path)
    a = p.parse_args()
    record = backup(a.model)
    if a.record:
        write_json(a.record, record)
    print(json.dumps(record, ensure_ascii=False, indent=2))
