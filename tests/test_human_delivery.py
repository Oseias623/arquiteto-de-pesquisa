"""Synthetic offline tests; no customer or course data."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / '.claude/skills/pesquisa-produto-automatica/scripts'
sys.path.insert(0, str(SCRIPTS))


class HumanDeliveryTests(unittest.TestCase):
    def test_menu_groups_source_ideas_not_execution_or_fixed_product(self):
        import human_delivery as h
        source = {'families': [{'id': 'f1', 'name': 'Quiet planning', 'argument': 'A calmer planning routine',
                               'evidence': ['A public notebook discussion describes quiet planning.'],
                               'status': 'proposed', 'review': 'pending'}],
                  'ideas': [{'id': str(i), 'family': 'f1', 'format': 'diary' if i % 2 else 'review',
                             'narrator': 'reader', 'hook': 'desk', 'enabled': i != 17} for i in range(20)]}
        before = copy.deepcopy(source)
        rows = h.menu_rows(source)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], 'Quiet planning')
        self.assertIn('19', rows[0][-1])
        self.assertNotIn('Lumi', str(rows))
        self.assertEqual(source, before)
        source['ideas'][0]['family'] = 'unknown'
        with self.assertRaises(ValueError):
            h.menu_rows(source)

    def test_human_layer_keeps_thirteen_original_sheets_and_metadata(self):
        import human_delivery as h
        from openpyxl import Workbook, load_workbook
        wb = Workbook(); wb.remove(wb.active)
        for i in range(13):
            ws = wb.create_sheet('Source ' + str(i))
            ws['A1'] = 'Original author text'; ws['B2'] = '=1+1'
            ws['C3'] = ''
            ws.sheet_format.outlineLevelCol = 2
            ws.column_dimensions.max_outline = 2
            ws.column_dimensions['D'].width = 27
        source = {'families': [{'id': 'f', 'name': 'Quiet planning', 'argument': 'Calm routine',
                               'evidence': ['Public discussion describes calm planning.'],
                               'status': 'proposed', 'review': 'pending'}],
                  'ideas': [{'id': 'i', 'family': 'f', 'enabled': True}]}
        with tempfile.TemporaryDirectory() as td:
            base, out = Path(td) / 'base.xlsx', Path(td) / 'out.xlsx'
            wb.save(base); original = base.read_bytes()
            h.build_human_layer(base, out, source)
            got = load_workbook(out)
            self.assertEqual(got.sheetnames[:4], ['COMECE AQUI', 'Ângulos para escolher', 'Mapa para escrever', 'Brief do anúncio'])
            self.assertEqual(len(got.sheetnames), 17)
            self.assertIsNone(got['Ângulos para escolher']['B3'].value)
            self.assertEqual(got['Ângulos para escolher']['A5'].value, 'Quiet planning')
            for i in range(13):
                ws = got['Source ' + str(i)]
                self.assertEqual(ws['A1'].value, 'Original author text')
                self.assertEqual(ws['B2'].value, '=1+1')
                self.assertEqual(ws['C3'].data_type, 'inlineStr')
                self.assertEqual(ws.sheet_format.outlineLevelCol, 2)
                self.assertEqual(ws.column_dimensions['D'].width, 27)
            self.assertEqual(base.read_bytes(), original)
            with self.assertRaises(ValueError):
                h.build_human_layer(base, out, source)
            got.close()

    def test_external_brief_rejects_internal_navigation_and_requires_reasoning(self):
        import human_delivery as h
        brief = {'Psychology': 'Observation: public notebook readers describe quiet planning. Choice: focus on planning, not performance. Hypothesis: a quiet routine may be relevant.',
                 'Production': 'Choice: a desk demonstration makes the planning activity visible; this is a proposed format, not a proven result.',
                 'CTA': 'Test: compare the desk demonstration with a product reveal, measuring qualified page visits. Destination: the verified public product page.'}
        decisions = {'status': 'confirmed_by_author', 'source': 'Synthetic author request',
                     'concept': 'Planning', 'format': 'Desk demonstration', 'production': 'Hands at desk'}
        text = h.render_external_brief(brief, author_decisions=decisions)
        self.assertIn('## Psychology', text)
        self.assertNotIn('concept_id', text)
        for forbidden in ('VOC-001', 'EV-99', 'CL-L01', 'concept_id', 'Voz do cliente', 'see sheet', 'A17:C17', 'spreadsheet', 'cell A17', 'célula A17', 'sheet A17', 'aba A17', 'pattern_id', 'research_observations'):
            bad = dict(brief, Psychology=brief['Psychology'] + ' ' + forbidden)
            with self.subTest(forbidden=forbidden), self.assertRaises(ValueError):
                h.render_external_brief(bad, author_decisions=decisions)
        private_brief = dict(brief, Production=brief['Production'] + ' A17')
        with self.subTest(private_identifier='A17'), self.assertRaises(ValueError):
            h.render_external_brief(private_brief, author_decisions=decisions,
                                    internal_identifiers=('A17',))
        for term in ('B12', 'D3', 'SPF50', 'Vitamin B12 and D3; sunscreen SPF50'):
            product_brief = dict(brief, Production=brief['Production'] + ' ' + term)
            before = copy.deepcopy((product_brief, decisions))
            with self.subTest(term=term):
                self.assertIn(term, h.render_external_brief(
                    product_brief, author_decisions=decisions))
                self.assertIn(term, h.render_external_brief(
                    product_brief, author_decisions=decisions, internal_identifiers=('A17',)))
                self.assertEqual((product_brief, decisions), before)
        for field in ('concept', 'format', 'production', 'source'):
            for sentinel in ('n/v', 'UNKNOWN', 'To be defined', 'n/a', 'pendente',
                             'pending', 'desconhecido', 'none', 'null', 'TBD', 'a definir'):
                bad_decisions = dict(decisions, **{field: sentinel})
                before = copy.deepcopy(bad_decisions)
                with self.subTest(field=field, sentinel=sentinel):
                    with self.assertRaises(ValueError):
                        h.render_external_brief(brief, author_decisions=bad_decisions)
                    self.assertEqual(bad_decisions, before)
        for term in ('B12', 'D3', 'SPF50'):
            with self.subTest(term=term):
                prose = dict(brief, Production='Choice: show the product labeled ' + term + '.')
                self.assertIn(term, h.render_external_brief(prose, author_decisions=decisions))
        with self.assertRaises(ValueError):
            h.render_external_brief(dict(brief, Psychology='Creates credibility.'), author_decisions=decisions)


if __name__ == '__main__':
    unittest.main()
