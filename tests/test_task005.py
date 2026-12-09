"""Organization acceptance: exact catalogs, protected views, H isolation, registry safety."""
from collections import defaultdict, Counter
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from model_common import ROOT, REQUIRED, concepts, digest, kind, properties, read_model
from prepare_task002 import EXPECTED, normalized
from task002_build import rows
from task005_build import MATERIALS, documentation

class Task005Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.current=read_model(ROOT/'models/sbertech.archimate')
        cls.before=read_model(ROOT/'models/checkpoints/task-005-before.archimate')
        cls.index={p['value']:e for e in concepts(cls.current) for p in properties(e) if p['key']=='ID'}
        cls.result=json.loads((ROOT/'reports/task-005-result.json').read_text(encoding='utf-8'))
        cls.native=json.loads((ROOT/'reports/task-005-native.json').read_text(encoding='utf-8'))
        cls.data={p.name:rows(p)[1] for p in MATERIALS.glob('*.csv')}

    def test_all_old_objects_and_thirty_one_views_unchanged(self):
        now={e.get('id'):e for e in concepts(self.current)}
        self.assertEqual(sum(kind(e)=='ArchimateDiagramModel' for e in concepts(self.before)),31)
        for e in concepts(self.before):self.assertEqual(normalized(e),normalized(now[e.get('id')]))
        self.assertEqual(digest(ROOT/'models/baseline/source.archimate'),EXPECTED)

    def test_exact_eight_view_memberships(self):
        actual_e=defaultdict(set);actual_r=defaultdict(set)
        codes={e.get('id'):key for key,e in self.index.items()}
        for key,v in self.index.items():
            if not key.startswith('EA-04'):continue
            actual_e[key].update(codes[e.get('archimateElement')] for e in v.iter('child') if e.get('archimateElement'))
            actual_r[key].update(codes[e.get('archimateRelationship')] for e in v.iter('sourceConnection'))
        self.assertEqual(len(actual_e),8)
        for name,key,actual in [('view-elements.csv','element_id',actual_e),('view-relationships.csv','relationship_id',actual_r)]:
            expected=defaultdict(set)
            for r in self.data[name]:expected[r['view_id']].add(r[key])
            self.assertEqual(dict(expected),dict(actual))

    def test_exact_active_catalog_and_deferred_absence(self):
        active=[r for r in self.data['elements.csv'] if r['action']=='create_or_reuse']
        self.assertEqual(Counter(r['type'] for r in active),{'BusinessActor':21,'BusinessRole':24})
        old={e.get('id') for e in concepts(self.before)}
        added=[e for e in concepts(self.current) if e.get('id') not in old]
        self.assertEqual(len(added),45+98+8)
        for r in self.data['elements.csv']:
            if r['action']!='create_or_reuse':self.assertNotIn(r['id'],self.index)
        for r in self.data['leadership.csv']:
            if r['action'] in ('registry_only','alias_only'):self.assertNotIn(r['id'],self.index)
        for r in self.data['tribes.csv']:self.assertNotIn(r['id'],self.index)
        for r in active:
            self.assertEqual(self.index[r['id']].get('name'),r['name'])
            self.assertEqual(kind(self.index[r['id']]),r['type'])

    def test_dependency_ids_and_types_preserved(self):
        old={p['value']:e for e in concepts(self.before) for p in properties(e) if p['key']=='ID'}
        self.assertEqual(len(self.data['dependencies.csv']),23)
        for r in self.data['dependencies.csv']:
            self.assertEqual(self.index[r['id']].get('id'),old[r['id']].get('id'))
            self.assertEqual(kind(self.index[r['id']]),r['type'])

    def test_hypotheses_only_in_hypothesis_view(self):
        hypotheses={r['id'] for r in self.data['relationships.csv'] if r['status']=='H'}
        self.assertEqual(len(hypotheses),12)
        memberships=self.data['view-relationships.csv']
        self.assertTrue(all(r['view_id']=='EA-04.7' for r in memberships if r['relationship_id'] in hypotheses))
        self.assertEqual({r['relationship_id'] for r in memberships if r['view_id']=='EA-04.7'},hypotheses)
        for r in self.data['relationships.csv']:
            if r['id'] in hypotheses:self.assertEqual(r['type'],'AssociationRelationship')

    def test_exact_relation_endpoints_metadata_and_evidence_refs(self):
        sources={r['source_id'] for r in rows(ROOT/'research/sources.csv')[1]}
        claims={r['claim_id'] for r in rows(ROOT/'research/claims.csv')[1]}
        for r in self.data['elements.csv']+self.data['relationships.csv']:
            if r['action']!='create_or_reuse':continue
            e=self.index[r['id']];p={x['key']:x['value'] for x in properties(e)}
            self.assertTrue(all(p.get(k) for k in REQUIRED));self.assertEqual(p['Статус'],r['status'])
            self.assertEqual(p['Источник'],r['source_ids']);self.assertEqual(p['claim_ids'],r['claim_ids'])
            self.assertEqual(p['Состояние архитектуры'],'AS-IS')
            self.assertTrue(set(p['Источник'].split(';'))<=sources);self.assertTrue(set(p['claim_ids'].split(';'))<=claims)
            if 'source_id' in r:
                self.assertEqual(kind(e),r['type']);self.assertEqual(e.get('source'),self.index[r['source_id']].get('id'))
                self.assertEqual(e.get('target'),self.index[r['target_id']].get('id'))

    def test_holders_and_tribes_in_documentation_without_person_actors(self):
        expected=documentation(self.data)
        for key,text in expected.items():self.assertEqual(self.index[key].findtext('documentation'),text)
        names={e.get('name') for e in concepts(self.current)}
        for r in self.data['leadership.csv']:self.assertNotIn(r['holder'],names)
        self.assertNotIn('OROLE-021',self.index)

    def test_old_registries_and_discovery_preserved(self):
        old=json.loads((ROOT/'reports/task-005-registry-before.json').read_text(encoding='utf-8'))
        for name,key in [('sources','source_id'),('claims','claim_id')]:
            now={r[key]:r for r in rows(ROOT/'research'/(name+'.csv'))[1]}
            for r in old[name]:self.assertEqual(r,now[r[key]])
        old=json.loads((ROOT/'reports/task-005-discovery-before.json').read_text(encoding='utf-8'))
        now={r['candidate_id']:r for r in rows(ROOT/'research/product-discovery.csv')[1]}
        for r in old['products']:self.assertEqual(r,now[r['candidate_id']])
        for path,sha in old['protected_files'].items():self.assertEqual(digest(ROOT/path),sha)
        for name in ['leadership.csv','organization-units.csv','tribes.csv','open-questions.csv']:
            self.assertEqual(rows(ROOT/'research/discovery/task-005'/name)[1],self.data[name])
            self.assertEqual(rows(ROOT/'research/organization'/name)[1],self.data[name])

    def test_native_metamodel_idempotence_and_current_receipt(self):
        sha=digest(ROOT/'models/sbertech.archimate')
        self.assertEqual(self.result['working_sha256'],sha);self.assertEqual(self.native['model_sha256'],sha)
        self.assertTrue(self.result['byte_identical_to_previous_run']);self.assertFalse(self.result['new_violations'])
        self.assertFalse(self.native['missing']);self.assertFalse(self.native['rejected'])
        self.assertEqual(len(self.native['relationships']),477);self.assertTrue(all(r['allowed'] for r in self.native['relationships']))
        for name,sha in self.result['material_sha256'].items():self.assertEqual(digest(MATERIALS/name),sha)

if __name__=='__main__':unittest.main()
