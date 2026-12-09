"""Lossless consolidation, scoped source migration, identity safety and repeatability."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from task007_common import *
from task007_build import reference_errors

class Task007Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=load_json(REPORTS/'before.json');cls.result=load_json(REPORTS/'result.json')
        cls.audit=load_json(REPORTS/'audit.json');cls.tables,cls.markdown,cls.counts=collect()
        cls.sources=records(ROOT/'research/sources.csv');cls.si={r['source_id']:r for r in cls.sources}
        cls.claims=records(ROOT/'research/claims.csv');cls.ci={r['claim_id']:r for r in cls.claims}
        cls.products=records(DEST/'products.csv');cls.pi={r['product_id']:r for r in cls.products}
        cls.mapping=cls.result['source_mapping']

    def test_ten_primary_packages_and_all_indexes_checked(self):
        self.assertEqual(len(self.counts),10);self.assertEqual(sum(r['files'] for r in self.counts),702)
        self.assertEqual(sum(r['cards'] for r in self.counts),601)
        self.assertEqual(self.audit['index_mismatches'],[]);self.assertEqual(self.audit['index_rows_checked'],9010)
        self.assertEqual([x['stage'] for x in self.result['stage_results']],PACKETS)
        self.assertTrue(all(x['check']=='PASS' for x in self.result['stage_results']))

    def test_model_baseline_exports_and_prior_registries_unchanged(self):
        for path,digest in self.before['protected'].items():self.assertEqual(sha(ROOT/path),digest,path)
        self.assertEqual(sha(self.before['external_source']),self.before['external_sha256'])
        self.assertEqual(self.result['working_model_sha256'],self.before['working_model_sha256'])

    def test_frozen_original_state_is_byte_exact(self):
        for path,digest in self.before['snapshot'].items():self.assertEqual(sha(SNAP/path),digest,path)

    def test_original_materials_and_instructions_not_modified(self):
        for path,digest in {**self.result['material_sha256'],**self.result['specification_sha256']}.items():
            self.assertEqual(sha(ROOT/path),digest,path)

    def test_catalog_exact_ids_original_fields_and_registry_only(self):
        self.assertEqual(set(self.pi),{f'PRD-{i:03}' for i in range(1,431)})
        self.assertEqual(len(self.products),430)
        for original in records(SNAP/'architecture/products/products.csv'):
            for k,v in original.items():self.assertEqual(self.pi[original['product_id']][k],v)
        for original in self.tables['new-products.csv']:
            mapped=scoped_map(original,self.mapping)
            for k,v in mapped.items():self.assertEqual(self.pi[original['product_id']][k],v)
        catalog=load_json(DEST/'catalog.json')
        self.assertIsNone(catalog['independent_product_count']);self.assertEqual(catalog['state'],'partial')
        self.assertEqual(sum(x['catalog_action']=='registry_only_pending_identity_check' for x in catalog['products']),251)
        self.assertFalse(any(x['comparison_complete']!='false' for x in catalog['products']))

    def test_all_179_existing_passports_are_prefixes_of_new_versions(self):
        for path in (SNAP/'architecture/products/passports').glob('*.md'):
            self.assertTrue((DEST/'passports'/path.name).read_bytes().startswith(path.read_bytes()),path.name)
        self.assertEqual(len(list((DEST/'passports').glob('*.md'))),430)

    def test_all_601_original_cards_preserved_byte_for_byte_and_appended(self):
        for package in PACKETS:
            for path in (ROOT/'tasks'/package/'comparisons').glob('*.md'):
                self.assertEqual((DEST/'provenance/task-007'/package/'comparisons'/path.name).read_bytes(),path.read_bytes())
                text=path.read_text(encoding='utf-8-sig')
                mapped=re.sub(r'(?<![\w-])S-\d+\b',lambda m:self.mapping.get(m[0],m[0]),text)
                self.assertIn(mapped,(DEST/'passports'/path.name).read_text(encoding='utf-8'))

    def test_existing_sources_and_claims_are_never_overwritten(self):
        for r in self.before['old_sources']:self.assertEqual(r,self.si[r['source_id']])
        for r in self.before['old_claims']:self.assertEqual(r,self.ci[r['claim_id']])
        self.assertEqual(len(self.si),len(self.sources));self.assertEqual(len(self.ci),len(self.claims))

    def test_22_approved_collisions_have_both_url_histories(self):
        self.assertEqual(len(self.mapping),22)
        self.assertEqual(set(self.mapping.values()),{f'S-{i}' for i in range(664,686)})
        old={r['source_id']:r for r in self.before['old_sources']}
        for row in self.tables['sources.csv']:
            sid=row['source_id'];target=self.mapping.get(sid,sid)
            self.assertEqual(canonical(self.si[target]['url']),canonical(row['url']))
            if sid in self.mapping:
                self.assertEqual(self.si[sid]['url'],old[sid]['url'])
                self.assertNotEqual(canonical(self.si[sid]['url']),canonical(self.si[target]['url']))
        unique(records(DEST/'source-crosswalk.csv'),'original_source_id')

    def test_all_2133_claims_preserve_ids_status_and_map_only_source_refs(self):
        fields=read_csv(ROOT/'research/claims.csv')[0]
        self.assertEqual(len(self.tables['claims.csv']),2133)
        for row in self.tables['claims.csv']:
            mapped=scoped_map(row,self.mapping)
            self.assertEqual({k:mapped[k] for k in fields},self.ci[row['claim_id']])

    def test_history_retains_every_original_csv_row_and_extra_source_locator(self):
        for name,original in self.tables.items():
            fields,actual=read_csv(DEST/'history'/name)
            self.assertEqual(actual,[{k:r.get(k,'') for k in fields} for r in original])
        observations=records(ROOT/'research/task-007/source-observations.csv')
        self.assertEqual(len(observations),579)
        self.assertEqual(len({r['source_id'] for r in observations}),555)
        for a,b in zip(observations,self.tables['sources.csv']):
            for k,v in b.items():self.assertEqual(a[k],v)
            self.assertEqual(a['canonical_source_id'],self.mapping.get(b['source_id'],b['source_id']))

    def test_every_registry_explicit_reference_resolves(self):
        names=['product-links.csv','identity-questions.csv','licenses.csv','registry-crosswalk.csv',
            'rights-and-distribution.csv','domain-objects.csv','external-dependencies.csv','internal-systems.csv',
            'package-inventory.csv','technology-alternatives.csv','comparison-updates.csv','comparison-register.csv','research-queue.csv']
        tables={name:records(DEST/name) for name in names}
        tables.update(products=self.products,claims=self.claims,sources=self.sources)
        self.assertEqual(reference_errors(tables,set(self.pi),set(self.si),set(self.ci)),[])

    def test_links_keep_all_437_old_ids_and_scope_two_new_observations(self):
        links=records(DEST/'product-links.csv');unique(links,'link_id');self.assertEqual(len(links),439)
        by_id={x['link_id']:x for x in links}
        for r in self.tables['product-links.csv']:
            for k,v in scoped_map(r,self.mapping).items():self.assertEqual(by_id[r['link_id']][k],v)
        for r in records(SNAP/'architecture/products/product-links.csv'):
            for k,v in r.items():self.assertEqual(by_id[r['id']][k],v)
        own=[r for r in links if r['link_id'].startswith('T7V-')]
        self.assertEqual(len(own),2)
        self.assertTrue(all(r['relation_kind']=='documented_name_correspondence' for r in own))

    def test_94_registry_rows_and_legal_uncertainty_preserved(self):
        registry=records(DEST/'registry-crosswalk.csv');self.assertEqual(len(registry),94)
        self.assertEqual(sum(r['registry_status_reported']=='active' for r in registry),93)
        self.assertEqual(sum(r['registry_status_reported']=='excluded' for r in registry),1)
        self.assertEqual(sum(r['mapping_status']=='I' for r in registry),2)
        self.assertEqual(len(records(DEST/'licenses.csv')),15)
        self.assertEqual(len(records(DEST/'rights-and-distribution.csv')),9)

    def test_identity_records_do_not_merge_prd_and_old_discoveries_retained(self):
        questions=records(DEST/'identity-questions.csv');unique(questions,'question_id');self.assertEqual(len(questions),89)
        cross=records(DEST/'product-crosswalk.csv');self.assertEqual(len(cross),430)
        self.assertTrue(all(r['original_product_id']==r['retained_product_id'] and r['semantic_merge']=='none' for r in cross))
        for name in ['prior-discovery.csv','prior-crosswalk.csv']:
            self.assertEqual((DEST/name).read_bytes(),(SNAP/'architecture/products'/name).read_bytes())

    def test_own_web_checks_are_not_all_provided_sources(self):
        audit=records(ROOT/'research/task-007/source-verification.csv')
        self.assertEqual(len(audit),18);self.assertEqual(sum(r['state']=='OPENED' for r in audit),12)
        self.assertEqual(sum(r['state']=='INACCESSIBLE' for r in audit),6)
        for r in audit:self.assertEqual(self.ci[r['claim_id']]['status'],'F' if r['state']=='OPENED' else 'U')
        self.assertEqual(self.ci['T7V-001']['status'],'U')

    def test_idempotent_outputs_and_no_spurious_complete(self):
        self.assertTrue(self.result['idempotent'])
        for path,digest in self.result['output_sha256'].items():self.assertEqual(sha(ROOT/path),digest,path)
        coverage=records(DEST/'comparison-coverage.csv');queue=records(DEST/'research-queue.csv')
        self.assertEqual(len(coverage),430);self.assertEqual(len(queue),430)
        self.assertTrue(all(r['research_state']=='partial' and r['comparison_complete']=='false' for r in coverage))
        self.assertEqual(self.result['complete_passports'],0)

    def test_reference_checker_catches_misresolved_colliding_and_missing_ids(self):
        errors=reference_errors({'x':[{'source_ids':'S-99999','product_id':'PRD-999','claim_ids':'missing'}]},set(self.pi),set(self.si),set(self.ci))
        self.assertEqual({r['field'] for r in errors},{'source_ids','product_id','claim_ids'})

if __name__=='__main__':unittest.main()
