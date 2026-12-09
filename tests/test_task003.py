"""TASK-003 acceptance, registry collision safety and preservation checks."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from model_common import ROOT, concepts, kind, properties, read_model
from prepare_task002 import normalized
from task002_build import rows
from task003_build import MATERIALS, merge_registry, merge_claim_registry, merge_accumulative

class Task003Tests(unittest.TestCase):
    def setUp(self):
        # Verify the accepted TASK-003 state once subsequent authorized stages exist.
        checkpoint=ROOT/'models/checkpoints/task-004-before.archimate'
        self.current=read_model(checkpoint if checkpoint.exists() else ROOT/'models/sbertech.archimate')
        self.by_code={p['value']:e for e in concepts(self.current) for p in properties(e) if p['key']=='ID'}

    def test_previous_twelve_views_unchanged(self):
        old=read_model(ROOT/'models/checkpoints/task-003-before.archimate')
        now={e.get('id'):e for e in concepts(self.current)}
        views=[e for e in concepts(old) if kind(e)=='ArchimateDiagramModel']
        self.assertEqual(len(views),12)
        for v in views:self.assertEqual(normalized(v),normalized(now[v.get('id')]))

    def test_exact_semantic_view_membership(self):
        actual_e=defaultdict(set);actual_r=defaultdict(set)
        id_to_code={e.get('id'):k for k,e in self.by_code.items()}
        for v in concepts(self.current):
            code=next((p['value'] for p in properties(v) if p['key']=='ID'),'')
            if not code.startswith('EA-02'):continue
            origin='EA-02.3' if code in ('EA-02.3a','EA-02.3b') else code
            actual_e[origin].update(id_to_code[e.get('archimateElement')] for e in v.iter('child') if e.get('archimateElement'))
            actual_r[origin].update(id_to_code[c.get('archimateRelationship')] for c in v.iter('sourceConnection'))
        for filename,key,actual in [('view-elements.csv','element_id',actual_e),('view-relationships.csv','relationship_id',actual_r)]:
            expected=defaultdict(set)
            for row in rows(MATERIALS/filename)[1]:expected[row['view_id']].add(row[key])
            self.assertEqual(dict(expected),dict(actual))

    def test_dependencies_keep_task002_xml_ids(self):
        before=json.loads((ROOT/'reports/task-003-before.json').read_text(encoding='utf-8'))
        old={p['value']:e['id'] for e in before['objects'] for p in e['properties'] if p['key']=='ID'}
        for row in rows(MATERIALS/'dependencies.csv')[1]:self.assertEqual(self.by_code[row['id']].get('id'),old[row['id']])

    def test_no_new_products_drivers_functions_or_hierarchy(self):
        old={e.get('id') for e in concepts(read_model(ROOT/'models/checkpoints/task-003-before.archimate'))}
        new=[e for e in concepts(self.current) if e.get('id') not in old]
        self.assertTrue(all(kind(e) in ('Stakeholder','Value','AssociationRelationship','ArchimateDiagramModel') for e in new))
        for row in rows(MATERIALS/'relationships.csv')[1]:
            props={p['key']:p['value'] for p in properties(self.by_code[row['id']])}
            self.assertEqual(props['Статус'],'I')
        self.assertNotIn('VAL-ST-013',self.by_code)

    def test_registry_old_rows_unchanged(self):
        before=json.loads((ROOT/'reports/task-003-registry-before.json').read_text(encoding='utf-8'))
        for name,key in [('sources','source_id'),('claims','claim_id')]:
            now={r[key]:r for r in rows(ROOT/'research'/(name+'.csv'))[1]}
            for old in before[name]:self.assertEqual(old,now[old[key]])

    def test_source_collision_is_local_and_repeatable(self):
        old=[{'source_id':'S-015','url':'old'}];new=[{'source_id':'S-015','url':'new'}]
        merged,mapping=merge_registry(old,new,'source_id')
        self.assertEqual(merged[0],old[0]);self.assertEqual(mapping['S-015'],'S-015-T003')
        again,new_mapping=merge_registry(merged,new,'source_id')
        self.assertEqual(again,merged);self.assertEqual(mapping,new_mapping)

    def test_claim_collision_rewrites_premises_idempotently(self):
        old=[{'claim_id':'F-024','statement':'old','premise_claim_ids':''}]
        new=[{'claim_id':'F-024','statement':'new','premise_claim_ids':''},
             {'claim_id':'I-005','statement':'inference','premise_claim_ids':'F-024'}]
        merged,mapping=merge_claim_registry(old,new)
        self.assertEqual(merged[0],old[0]);self.assertEqual(merged[-1]['premise_claim_ids'],mapping['F-024'])
        again,remap=merge_claim_registry(merged,new)
        self.assertEqual(again,merged);self.assertEqual(remap,mapping)

    def test_accumulation_does_not_merge_versions_by_name(self):
        old=[{'candidate_id':'A','name':'Product','kind':'Version','version':'1'}]
        incoming=[{'candidate_id':'B','name':'Product','kind':'Version','version':'2'}]
        merged,_=merge_accumulative(old,incoming,'candidate_id')
        self.assertEqual(len(merged),2)
        again,_=merge_accumulative(merged,incoming,'candidate_id');self.assertEqual(again,merged)

if __name__=='__main__':unittest.main()
