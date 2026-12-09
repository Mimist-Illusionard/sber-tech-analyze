"""Mutation tests run only in temporary files; authoritative model is never written."""
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from model_common import default_model, read_model
from validate_model import validate
from inventory_model import inventory

class ModelToolsTests(unittest.TestCase):
    def check_mutation(self, mutate, expected):
        root = read_model(default_model())
        mutate(root)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test.archimate'
            ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)
            result = validate(path)
            self.assertIn(expected, result['codes'])

    def test_inventory_is_repeatable(self):
        self.assertEqual(inventory(default_model()), inventory(default_model()))

    def test_duplicate_id(self):
        self.check_mutation(lambda r: r.findall('.//element')[1].set('id', r.findall('.//element')[0].get('id')), 'DUPLICATE_ID')

    def test_dangling_reference(self):
        self.check_mutation(lambda r: r.find('.//sourceConnection').set('target', 'missing'), 'DANGLING_REFERENCE')

    def test_diagram_endpoint_mismatch(self):
        def mutate(root):
            c = root.find('.//sourceConnection')
            c.set('target', c.get('source'))
        self.check_mutation(mutate, 'DIAGRAM_ENDPOINT_MISMATCH')

    def test_baseline_removed_view(self):
        root = read_model(default_model())
        folder = next(f for f in root.iter('folder') if f.get('type') == 'diagrams')
        folder.remove(folder[0])
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'removed.archimate'
            ET.ElementTree(root).write(p, encoding='utf-8')
            self.assertIn('BASELINE_VIEW_REMOVED', validate(p, default_model())['codes'])

    def test_inverse_reference(self):
        self.check_mutation(lambda r: r.find('.//sourceConnection').set('id', 'changed-id'), 'DANGLING_REFERENCE')

    def test_zip_container(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'packed.archimate'
            with zipfile.ZipFile(p, 'w') as z:
                z.write(default_model(), 'model.xml')
            self.assertEqual(inventory(p)['counts'], inventory(default_model())['counts'])

    def test_rejects_entities(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'unsafe.archimate'
            p.write_text('<!DOCTYPE test [<!ENTITY x "value">]><test/>', encoding='utf-8')
            with self.assertRaises(ValueError): read_model(p)

if __name__ == '__main__':
    unittest.main()
