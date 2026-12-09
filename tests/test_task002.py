"""TASK-002 acceptance invariants against produced native model, no mutation."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from model_common import ROOT, concepts, digest, read_model, properties
from prepare_task002 import EXPECTED, normalized

class Task002Tests(unittest.TestCase):
    def setUp(self):
        self.baseline=read_model(ROOT/'models/baseline/source.archimate')
        self.working=read_model(ROOT/'models/sbertech.archimate')
        self.by_id={e.get('id'):e for e in concepts(self.working)}
        self.by_code={p['value']:e for e in concepts(self.working) for p in properties(e) if p['key']=='ID'}

    def test_baseline_and_legacy_content_unchanged(self):
        self.assertEqual(digest(ROOT/'models/baseline/source.archimate'),EXPECTED)
        for old in concepts(self.baseline):
            current=self.by_id[old.get('id')]
            if old.get('id')=='id-9bbbb3f45e2a58009236d0394c595cca':
                # TASK-003 explicitly reuses FSTEC and adds evidence without replacing legacy fields.
                self.assertEqual(old.attrib,current.attrib)
                for p in properties(old):self.assertIn(p,properties(current))
            else:self.assertEqual(normalized(old),normalized(current))

    def test_external_actors_and_roles_are_outside_scope_group(self):
        ea=self.by_code['EA-01'];boundary_id=self.by_code['GRP-001'].get('id')
        boundary=next(e for e in ea.iter('child') if e.get('archimateElement')==boundary_id)
        inside={e.get('archimateElement') for e in boundary.iter('child')}
        self.assertIn(self.by_code['ENT-001'].get('id'),inside)
        for code in ['EXT-001']+['ROLE-%03d'%i for i in range(1,7)]:
            self.assertNotIn(self.by_code[code].get('id'),inside)

    def test_deferred_hypothesis_is_not_materialized(self):
        for code in ['BF-007','BS-006','REL-EA-008']:
            self.assertNotIn(code,self.by_code)

    def test_partner_specialization_is_inference_and_not_extra_channel_hop(self):
        rel=self.by_code['REL-CH-005']
        self.assertEqual(rel.get('source'),self.by_code['ROLE-007'].get('id'))
        self.assertEqual(rel.get('target'),self.by_code['ROLE-005'].get('id'))
        self.assertEqual({p['key']:p['value'] for p in properties(rel)}['Статус'],'I')
        chain=self.by_code['REL-CH-004']
        self.assertEqual(chain.get('source'),self.by_code['ROLE-007'].get('id'))
        self.assertEqual(chain.get('target'),self.by_code['ROLE-008'].get('id'))

if __name__=='__main__':unittest.main()
