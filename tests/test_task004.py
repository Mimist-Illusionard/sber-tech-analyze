"""TASK-004 acceptance: protected history, exact scope and evidence preservation."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from model_common import ROOT, REQUIRED, concepts, digest, kind, properties, read_model
from prepare_task002 import normalized
from task002_build import rows
from task004_build import MATERIALS, strict_merge

class Task004Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model_path=ROOT/'models/checkpoints/task-005-before.archimate'
        if not cls.model_path.exists():cls.model_path=ROOT/'models/sbertech.archimate'
        cls.current=read_model(cls.model_path)
        cls.before=read_model(ROOT/'models/checkpoints/task-004-before.archimate')
        cls.index={p['value']:e for e in concepts(cls.current) for p in properties(e) if p['key']=='ID'}
        cls.result=json.loads((ROOT/'reports/task-004-result.json').read_text(encoding='utf-8'))
        cls.native=json.loads((ROOT/'reports/task-004-native.json').read_text(encoding='utf-8'))

    def test_all_previous_objects_and_nineteen_views_unchanged(self):
        now={e.get('id'):e for e in concepts(self.current)}
        views=[e for e in concepts(self.before) if kind(e)=='ArchimateDiagramModel']
        self.assertEqual(len(views),19)
        for e in concepts(self.before):self.assertEqual(normalized(e),normalized(now[e.get('id')]))

    def test_exact_twelve_view_memberships(self):
        actual_e=defaultdict(set);actual_r=defaultdict(set)
        codes={e.get('id'):k for k,e in self.index.items()}
        for key,v in self.index.items():
            if not key.startswith('EA-03'):continue
            actual_e[key].update(codes[e.get('archimateElement')] for e in v.iter('child') if e.get('archimateElement'))
            actual_r[key].update(codes[e.get('archimateRelationship')] for e in v.iter('sourceConnection'))
        self.assertEqual(len(actual_e),12)
        for filename,key,actual in [('view-elements.csv','element_id',actual_e),('view-relationships.csv','relationship_id',actual_r)]:
            expected=defaultdict(set)
            for r in rows(MATERIALS/filename)[1]:expected[r['view_id']].add(r[key])
            self.assertEqual(dict(expected),dict(actual))

    def test_dependencies_preserve_xml_ids(self):
        old={p['value']:e for e in concepts(self.before) for p in properties(e) if p['key']=='ID'}
        deps=rows(MATERIALS/'dependencies.csv')[1];self.assertEqual(len(deps),25)
        for d in deps:self.assertEqual(self.index[d['id']].get('id'),old[d['id']].get('id'))

    def test_exact_catalog_metadata_and_no_unrequested_concepts(self):
        old={e.get('id') for e in concepts(self.before)}
        new=[e for e in concepts(self.current) if e.get('id') not in old]
        expected=rows(MATERIALS/'elements.csv')[1]+rows(MATERIALS/'relationships.csv')[1]
        self.assertEqual(len(new),62+118+12)
        for r in expected:
            e=self.index[r['id']];p={x['key']:x['value'] for x in properties(e)}
            self.assertEqual(kind(e),r['type']);self.assertEqual(e.get('name'),r['name'])
            self.assertTrue(all(p.get(k) for k in REQUIRED))
            self.assertEqual(p['Статус'],r['status']);self.assertEqual(p['Источник'],r['source_ids'])
            self.assertEqual(p['claim_ids'],r['claim_ids']);self.assertEqual(p['Состояние архитектуры'],'AS-IS')
        self.assertFalse(any(kind(e) in ('BusinessActor','BusinessRole','Product','ApplicationComponent','TriggeringRelationship') for e in new))

    def test_expected_and_reported_outcomes_separate(self):
        for i in range(1,10):
            p={x['key']:x['value'] for x in properties(self.index[f'MOT-O-{i:02}'])}
            self.assertEqual(p['Статус'],'I');self.assertIn('Ожидаемый',p['Вид результата'])
        for i in range(1,4):
            p={x['key']:x['value'] for x in properties(self.index[f'MOT-OBS-{i:02}'])}
            self.assertEqual(p['Статус'],'F');self.assertIn('Публично',p['Вид результата'])
        rels=[r for r in rows(MATERIALS/'relationships.csv')[1] if r['type']=='RealizationRelationship']
        self.assertEqual(len(rels),9)
        for r in rels:
            e=self.index[r['id']]
            self.assertTrue(r['source_id'].startswith('MOT-O-'));self.assertTrue(r['target_id'].startswith('MOT-G-'))
            self.assertEqual(e.get('source'),self.index[r['source_id']].get('id'))
            self.assertEqual(e.get('target'),self.index[r['target_id']].get('id'))

    def test_registry_and_discovery_preservation(self):
        before=json.loads((ROOT/'reports/task-004-registry-before.json').read_text(encoding='utf-8'))
        for name,key in [('sources','source_id'),('claims','claim_id')]:
            now={r[key]:r for r in rows(ROOT/'research'/(name+'.csv'))[1]}
            for r in before[name]:self.assertEqual(r,now[r[key]])
        old=json.loads((ROOT/'reports/task-004-discovery-before.json').read_text(encoding='utf-8'))
        for name in ['product-discovery.csv','organization-discovery.csv']:
            now={r['candidate_id']:r for r in rows(ROOT/'research'/name)[1]}
            for r in old[name]:self.assertEqual(r,now[r['candidate_id']])
            for r in rows(MATERIALS/name)[1]:self.assertEqual(r,now[r['candidate_id']])

    def test_metrics_remain_proposals_outside_model(self):
        metrics=rows(MATERIALS/'proposed-metrics.csv')[1]
        self.assertEqual(len(metrics),9)
        self.assertTrue(all(r['status']=='P' for r in metrics))
        self.assertEqual(rows(ROOT/'architecture/motivation/proposed-metrics.csv')[1],metrics)

    def test_conflicting_registry_data_not_overwritten(self):
        old=[{'id':'A','text':'old'}];new=[{'id':'A','text':'new'}]
        merged,conflicts=strict_merge(old,new,'id')
        self.assertEqual(merged,old);self.assertEqual(conflicts,['A'])

    def test_final_receipts_and_idempotence(self):
        self.assertEqual(digest(self.model_path),self.result['working_sha256'])
        self.assertTrue(self.result['byte_identical_to_previous_run'])
        self.assertFalse(self.result['new_violations']);self.assertFalse(self.native['rejected'])
        self.assertFalse(self.native['missing']);self.assertEqual(len(self.native['relationships']),379)
        self.assertTrue(all(r['allowed'] for r in self.native['relationships']))
        for name,sha in self.result['material_sha256'].items():self.assertEqual(digest(MATERIALS/name),sha)

if __name__=='__main__':unittest.main()
