"""Product inventory preservation, evidence references, identity and rerun checks."""
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from model_common import ROOT, digest
from task002_build import rows
from task006_build import MATERIALS, DEST, ADDENDUM, canonical, parse_addendum
from task004_build import strict_merge

# TASK-007 extends the same live catalog. Validate TASK-006's exact frozen output
# against the pre-TASK-007 snapshot; evidence checks below still use the live union.
SNAP=ROOT/'backups/task-007-before'
if (ROOT/'reports/task-007/before.json').exists():
    DEST=SNAP/'architecture/products'

class Task006Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=json.loads((ROOT/'reports/task-006-result.json').read_text(encoding='utf-8'))
        cls.before=json.loads((ROOT/'reports/task-006-before.json').read_text(encoding='utf-8'))

    def test_exact_product_records_without_merging_or_completeness_upgrade(self):
        self.assertEqual(rows(DEST/'products.csv'),rows(MATERIALS/'products.csv'))
        data=json.loads((DEST/'catalog.json').read_text(encoding='utf-8'))
        self.assertEqual(len(data['products']),179);self.assertIsNone(data['independent_product_count'])
        self.assertEqual({r['product_id'] for r in data['products']},{r['product_id'] for r in rows(MATERIALS/'products.csv')[1]})
        self.assertFalse(any(r['passport_state']=='complete' for r in data['products']))

    def test_every_original_passport_preserved_and_comparison_pending_explicit(self):
        for source in (MATERIALS/'passports').glob('*.md'):
            raw=source.read_bytes()
            self.assertEqual((DEST/'provenance/task-006/passports'/source.name).read_bytes(),raw)
            working=(DEST/'passports'/source.name).read_bytes()
            self.assertTrue(working.startswith(raw));self.assertIn('## 8.'.encode(),working)
        coverage=rows(DEST/'comparison-coverage.csv')[1]
        self.assertEqual(len(coverage),179);self.assertTrue(all(r['comparison_complete']=='false' for r in coverage))
        self.assertEqual(sum(r['comparison_state']=='provided_first_pass' for r in coverage),12)

    def test_old_evidence_rows_preserved_and_ids_unique(self):
        for name,key in [('sources','source_id'),('claims','claim_id')]:
            current=rows(ROOT/'research'/(name+'.csv'))[1];index={r[key]:r for r in current}
            self.assertEqual(len(index),len(current))
            for old in self.before[name]:self.assertEqual(old,index[old[key]])
            for incoming in rows(MATERIALS/(name+'.csv'))[1]:self.assertEqual(incoming,index[incoming[key]])

    def test_all_claim_source_and_premise_references_resolve(self):
        sources={r['source_id'] for r in rows(ROOT/'research/sources.csv')[1]}
        claims=rows(ROOT/'research/claims.csv')[1];cids={r['claim_id'] for r in claims}
        for r in claims:
            self.assertTrue(set(filter(None,r['source_ids'].split(';')))<=sources)
            self.assertTrue(set(filter(None,r['premise_claim_ids'].split(';')))<=cids)
        for r in rows(DEST/'products.csv')[1]:self.assertTrue(set(r['source_ids'].split(';'))<=sources)

    def test_all_sixty_six_discoveries_and_crosswalk_preserved(self):
        self.assertEqual(rows(ROOT/'research/product-discovery.csv'),rows(MATERIALS/'prior-discovery.csv'))
        cross=rows(DEST/'prior-crosswalk.csv')[1]
        self.assertEqual(len(cross),66)
        self.assertEqual({r['candidate_id'] for r in cross},{r['candidate_id'] for r in rows(ROOT/'research/product-discovery.csv')[1]})

    def test_identity_hypotheses_and_product_links_not_archimate_commands(self):
        for name in ['identity-questions.csv','product-links.csv','research-queue.csv']:
            self.assertEqual(rows(DEST/name),rows(MATERIALS/name))
        questions=rows(DEST/'identity-questions.csv')[1]
        self.assertEqual(len(questions),13);self.assertTrue(all(r['status']=='H' for r in questions))
        for name,sha in self.before['protected'].items():self.assertEqual(digest(ROOT/name),sha)
        self.assertEqual(digest(self.before['external_source']),self.before['external_sha256'])

    def test_addendum_url_deduplication_and_analytical_claims(self):
        mapping=rows(DEST/'comparisons/source-mapping.csv')[1]
        sources={r['source_id']:r for r in rows(ROOT/'research/sources.csv')[1]}
        seen={}
        for r in mapping:
            url=canonical(r['url']);self.assertEqual(canonical(sources[r['source_id']]['url']),url)
            if url in seen:self.assertEqual(seen[url],r['source_id'])
            seen[url]=r['source_id']
        blocks=parse_addendum(ADDENDUM.read_text(encoding='utf-8-sig'))
        self.assertEqual(len(blocks),12)
        claims={r['claim_id']:r for r in rows(ROOT/'research/claims.csv')[1]}
        for b in blocks:
            text=(DEST/'comparisons'/(b['product_id']+'.md')).read_text(encoding='utf-8')
            self.assertIn(b['body'],text)
            self.assertEqual(claims['CL-006-CMP-'+b['product_id'][-3:]]['status'],'I')

    def test_unchecked_sources_are_not_reported_as_opened(self):
        audit=rows(ROOT/'research/task-006-source-verification.csv')[1]
        opened={r['source_id'] for r in audit if r['codex_check']=='OPENED'}
        self.assertEqual(opened,{'S-084','S-085','S-089','S-095'})
        self.assertTrue(all(r['codex_date']=='' for r in audit if r['codex_check']=='NOT RUN'))

    def test_idempotence_material_receipt_and_generated_artifacts(self):
        self.assertTrue(self.result['idempotent'])
        for path,sha in self.result['output_sha256'].items():
            frozen=SNAP/path
            self.assertEqual(digest(frozen if frozen.exists() else ROOT/path),sha)
        for path,sha in self.result['material_sha256'].items():self.assertEqual(digest(MATERIALS/path),sha)
        self.assertEqual(digest(ADDENDUM),self.result['addendum_sha256'])
        self.assertEqual(self.result['working_model_sha256'],digest(ROOT/'models/sbertech.archimate'))

    def test_conflicting_product_id_does_not_replace_old_record(self):
        old=[{'product_id':'PRD-010','name':'original'}]
        merged,conflicts=strict_merge(old,[{'product_id':'PRD-010','name':'different'}],'product_id')
        self.assertEqual(merged,old);self.assertEqual(conflicts,['PRD-010'])

if __name__=='__main__':unittest.main()
