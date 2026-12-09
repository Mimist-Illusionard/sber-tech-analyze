"""Structural and evidence checks; metamodel legality requires separate Archi/jArchi check.
Exit codes: 0 no errors, 1 validation errors, 2 input/processing failure.
Warnings do not prove domain statements false and do not modify metadata.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from model_common import ROOT, REQUIRED, category, concepts, default_model, digest, kind, properties, read_model, write_json

def validate(path, baseline=None):
    root = read_model(path)
    issues = []
    def add(level, code, node, detail):
        issues.append({'severity': level, 'code': code, 'id': node.get('id'), 'detail': detail})
    nodes = list(root.iter())
    if not root.get('id'):
        add('ERROR', 'MISSING_ID', root, 'model')
    index = {e.get('id'): e for e in nodes if e.get('id')}
    for ident, count in Counter(e.get('id') for e in nodes if e.get('id')).items():
        if count > 1: add('ERROR', 'DUPLICATE_ID', index[ident], str(count))
    for e in nodes:
        if e.tag in ('element', 'folder', 'child', 'sourceConnection') and not e.get('id'):
            add('ERROR', 'MISSING_ID', e, e.tag)
        for attr in ('source', 'target', 'archimateElement', 'archimateRelationship', 'model', 'targetConnections'):
            for ref in e.get(attr, '').split():
                if ref not in index: add('ERROR', 'DANGLING_REFERENCE', e, attr + '=' + ref)
    objects = concepts(root)
    semantic = {e.get('id'): e for e in objects if category(e) != 'views'}
    names, relation_keys = defaultdict(list), defaultdict(list)
    for e in objects:
        if not kind(e): add('ERROR', 'MISSING_TYPE', e, 'xsi:type absent')
        if category(e) == 'views': continue
        if category(e) == 'elements':
            names[(kind(e), e.get('name', '').strip().casefold())].append(e)
        if category(e) == 'relationships':
            for attr in ('source', 'target'):
                if e.get(attr) not in semantic: add('ERROR', 'INVALID_RELATION_ENDPOINT', e, attr)
            relation_keys[(kind(e), e.get('source'), e.get('target'), e.get('name', ''))].append(e)
        props = properties(e)
        values = {p['key']: p['value'] for p in props}
        missing = [k for k in REQUIRED if not values.get(k, '').strip()]
        if missing: add('WARNING', 'MISSING_EVIDENCE_PROPERTIES', e, missing)
        for key, count in Counter(p['key'] for p in props).items():
            if count > 1: add('WARNING', 'DUPLICATE_PROPERTY', e, key)
        if values.get('Статус') and values['Статус'] not in ('F', 'I', 'H', 'P', 'U'):
            add('ERROR', 'INVALID_EVIDENCE_STATUS', e, values['Статус'])
        if values.get('Статус') == 'F' and (not values.get('Источник') or not values.get('Основание')):
            add('ERROR', 'UNSUPPORTED_FACT', e, 'F requires source and rationale; content still needs manual verification')
        if values.get('Дата проверки'):
            try: date.fromisoformat(values['Дата проверки'])
            except ValueError: add('WARNING', 'INVALID_VERIFICATION_DATE', e, values['Дата проверки'])
        if values.get('Состояние архитектуры') and values['Состояние архитектуры'] not in ('AS-IS', 'TO-BE'):
            add('WARNING', 'UNKNOWN_ARCHITECTURE_STATE', e, values['Состояние архитектуры'])
    for (t, name), group in names.items():
        if name and len(group) > 1:
            add('WARNING', 'POSSIBLE_DUPLICATE_NAME', group[0], [e.get('id') for e in group])
    for group in relation_keys.values():
        if len(group) > 1: add('WARNING', 'POSSIBLE_DUPLICATE_RELATION', group[0], [e.get('id') for e in group])
    for view in (e for e in objects if category(e) == 'views'):
        local = {e.get('id'): e for e in view.iter() if e.get('id')}
        for child in view.iter('child'):
            ref = child.get('archimateElement')
            if ref and (ref not in semantic or category(semantic[ref]) != 'elements'):
                add('ERROR', 'INVALID_DIAGRAM_ELEMENT', child, ref)
            b = child.find('bounds')
            try:
                if b is None or float(b.get('width', '0')) <= 0 or float(b.get('height', '0')) <= 0:
                    add('WARNING', 'INVALID_BOUNDS', child, view.get('id'))
            except ValueError: add('ERROR', 'NON_NUMERIC_BOUNDS', child, view.get('id'))
        for connection in view.iter('sourceConnection'):
            for attr in ('source', 'target'):
                if connection.get(attr) not in local:
                    add('ERROR', 'CROSS_VIEW_ENDPOINT', connection, attr)
            rel = semantic.get(connection.get('archimateRelationship'))
            if connection.get('archimateRelationship') and (rel is None or category(rel) != 'relationships'):
                add('ERROR', 'INVALID_DIAGRAM_RELATION', connection, connection.get('archimateRelationship'))
            if rel is not None:
                for attr in ('source', 'target'):
                    endpoint = local.get(connection.get(attr))
                    # Relationship-to-relationship endpoints are diagram connections.
                    if endpoint is not None:
                        represented = endpoint.get('archimateElement') or endpoint.get('archimateRelationship')
                        if represented != rel.get(attr):
                            add('ERROR', 'DIAGRAM_ENDPOINT_MISMATCH', connection, attr)
            target = local.get(connection.get('target'))
            if target is not None and connection.get('id') not in target.get('targetConnections', '').split():
                add('ERROR', 'MISSING_INVERSE_CONNECTION', connection, connection.get('target'))
        for node in local.values():
            for incoming in node.get('targetConnections', '').split():
                c = local.get(incoming)
                if c is None or c.tag != 'sourceConnection' or c.get('target') != node.get('id'):
                    add('ERROR', 'INVALID_INVERSE_CONNECTION', node, incoming)
    baseline_result = {'status': 'NOT RUN'}
    if baseline:
        old = read_model(baseline)
        old_ids = {e.get('id') for e in old.iter() if e.get('id')}
        missing = sorted(old_ids - index.keys())
        for ident in missing: add('ERROR', 'BASELINE_ID_REMOVED', old, ident)
        old_views = {e.get('id') for e in concepts(old) if category(e) == 'views'}
        now_views = {e.get('id') for e in objects if category(e) == 'views'}
        for ident in sorted(old_views - now_views): add('ERROR', 'BASELINE_VIEW_REMOVED', old, ident)
        baseline_result = {'status': 'FAIL' if missing else 'PASS', 'missing_ids': missing,
                           'missing_views': sorted(old_views - now_views)}
    errors = sum(i['severity'] == 'ERROR' for i in issues)
    structural_errors = sum(i['severity'] == 'ERROR' and i['code'] not in ('INVALID_EVIDENCE_STATUS', 'UNSUPPORTED_FACT') for i in issues)
    return {'model_sha256': digest(path), 'structural_status': 'FAIL' if structural_errors else 'PASS',
            'validation_status': 'FAIL' if errors else 'PASS',
            'errors': errors, 'warnings': sum(i['severity'] == 'WARNING' for i in issues),
            'codes': dict(Counter(i['code'] for i in issues)), 'baseline': baseline_result,
            'metamodel': {'status': 'NOT RUN', 'reason': 'Run check_archi.ajs with installed Archi; XML syntax is insufficient'},
            'source_truth_verification': 'NOT RUN', 'visual_review': 'NOT RUN', 'issues': issues}

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', nargs='?', type=Path, default=default_model())
    p.add_argument('--baseline', type=Path)
    p.add_argument('--output', type=Path, default=ROOT / 'reports/validation.json')
    a = p.parse_args()
    try:
        result = validate(a.model, a.baseline)
        write_json(a.output, result)
        print({k: result[k] for k in ('structural_status', 'errors', 'warnings', 'codes')})
        sys.exit(1 if result['errors'] else 0)
    except (OSError, ValueError, ET.ParseError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
