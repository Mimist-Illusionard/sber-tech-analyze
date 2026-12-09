"""Prepare TASK-002 working copy through jArchi; preserve all legacy semantic objects.
Stops if Archi has any visible main window. Does not build the missing analyst catalog.
"""
from pathlib import Path
import json
import shutil
import subprocess
import uuid
from model_common import ROOT, digest, read_model, concepts, write_json
from backup_model import backup
from inventory_model import inventory
from validate_model import validate

EXPECTED = 'f062620653376db8c32ed75df88fd7850baa99d969773cfc5ca546037ca1e765'

def normalized(node):
    return (node.tag, tuple(sorted(node.attrib.items())),
            node.text if node.text and node.text.strip() else '', tuple(normalized(c) for c in node))

def main():
    baseline = ROOT / 'models/baseline/source.archimate'
    original = Path(json.loads((ROOT / 'reports/baseline.json').read_text(encoding='utf-8'))['source'])
    if digest(baseline) != EXPECTED or digest(original) != EXPECTED:
        raise ValueError('Baseline or original source differs from approved TASK-002 SHA-256')
    shell = shutil.which('pwsh') or shutil.which('powershell')
    if not shell: raise RuntimeError('PowerShell is required for installed Archi CLI')
    windows = subprocess.run([shell, '-NoProfile', '-Command',
        "Get-Process Archi -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -ExpandProperty MainWindowTitle"],
        capture_output=True, text=True, check=False)
    if windows.stdout.strip(): raise RuntimeError('Close Archi GUI before preparing the working model: ' + windows.stdout)
    working = ROOT / 'models/sbertech.archimate'
    input_path = working if working.exists() else baseline
    before_sha = digest(input_path)
    receipt = backup(input_path)
    runtime = ROOT / '.runtime'
    runtime.mkdir(exist_ok=True)
    stage = runtime / ('task002-prepared-' + uuid.uuid4().hex + '.archimate')
    write_json(ROOT / 'reports/task-002-before.json', inventory(baseline))
    write_json(runtime / 'task002-prepare.json', {'input': str(input_path), 'output': str(stage)})
    subprocess.run([shell, '-NoProfile', '-File', str(ROOT / 'scripts/archi-cli.ps1'),
                    '--script.runScript', str(ROOT / 'scripts/prepare_task002.ajs'), '--abortOnException'], check=True)
    old = {e.get('id'): normalized(e) for e in concepts(read_model(baseline))}
    new = {e.get('id'): normalized(e) for e in concepts(read_model(stage))}
    if old != new: raise ValueError('Preparation unexpectedly changed legacy semantic objects or view internals')
    staged_root = read_model(stage)
    views_root = next(f for f in staged_root.iter('folder') if f.get('type') == 'diagrams')
    legacy = [f for f in views_root.findall('folder') if f.get('name') == 'Направление интеграции и внедрения']
    enterprise = [f for f in views_root.findall('folder') if f.get('name') == 'Архитектура предприятия AS-IS']
    if len(legacy) != 1 or len(enterprise) != 1 or len(legacy[0].findall('element')) != 10:
        raise ValueError('Unexpected Views folder organization')
    result = validate(stage, baseline)
    if result['structural_status'] != 'PASS': raise ValueError('Structural validation failed')
    base_issues = validate(baseline)['issues']
    if result['issues'] != base_issues: raise ValueError('New validation issues were introduced')
    if digest(input_path) != before_sha: raise ValueError('Input changed concurrently; output not published')
    if digest(baseline) != EXPECTED or digest(original) != EXPECTED: raise ValueError('Protected input changed')
    if input_path == baseline and working.exists(): raise ValueError('Working file appeared concurrently')
    stage.replace(working)
    write_json(ROOT / 'reports/task-002-working-inventory.json', inventory(working))
    write_json(ROOT / 'reports/task-002-working-validation.json', validate(working, baseline))
    write_json(ROOT / 'reports/task-002-prepare.json', {
        'phase': 'PREPARATION_ONLY_AWAITING_ANALYST_TABLES',
        'baseline_sha256': EXPECTED, 'working_sha256': digest(working), 'input_backup': receipt,
        'legacy_objects_preserved': len(old), 'new_semantic_objects': 0,
        'new_validation_issues': 0, 'working': str(working.relative_to(ROOT)),
        'byte_identical_to_previous_working': working == input_path and digest(working) == before_sha})
    print('TASK002 PREPARATION PASS; analyst catalogs still required')

if __name__ == '__main__': main()
