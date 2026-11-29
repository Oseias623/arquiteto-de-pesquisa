"""Synthetic, offline evidence boundary regressions. No real ads or VOC."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / '.claude/skills/pesquisa-produto-automatica/scripts'
sys.path.insert(0, str(SCRIPTS))
from breakthrough import normalizar_breakthrough


def fixture():
    return {'schema_version': '2.0', 'research_observations': {
        'sampling_unit': 'unique_ad_id', 'scope': 'niche',
        'sample': [
            {'ad_id': '0001', 'scope': 'niche', 'reference': 'https://example.test/ad/0001', 'verified': True},
            {'ad_id': '0001', 'scope': 'niche', 'reference': 'https://example.test/ad/0001', 'verified': True},
            {'ad_id': '0002', 'scope': 'niche', 'reference': 'https://example.test/ad/0002', 'verified': True}],
        'patterns': [{'pattern_id': 'P1', 'dimension': 'angle', 'label': 'Quiet planning',
                      'ad_ids': ['0001', '0001'], 'count': 20, 'denominator': 20}],
        'limitations': ['Convenience sample; not the market.']},
        'hypotheses': [{'hypothesis_id': 'H' + str(i), 'status': 'suggested',
                        'observation_ids': ['P1']} for i in range(20)],
        'author_decisions': {}}


class ObservationContractTests(unittest.TestCase):
    def test_legacy_mechanism_dimension_has_audited_ad_counts(self):
        data = fixture()
        data['research_observations']['patterns'][0]['dimension'] = 'mechanism'
        got = normalizar_breakthrough(data)['research_observations']['patterns'][0]
        self.assertEqual((got['count'], got['denominator']), (1, 2))

    def test_twenty_ideas_are_not_twenty_observed_angles(self):
        data = fixture(); before = copy.deepcopy(data)
        got = normalizar_breakthrough(data)
        pattern = got['research_observations']['patterns'][0]
        self.assertEqual((pattern['count'], pattern['denominator']), (1, 2))
        self.assertEqual(pattern['ad_ids'], ['0001'])
        self.assertEqual(len(got['hypotheses']), 20)
        self.assertEqual(got['author_decisions'], {})
        self.assertEqual(data, before)

    def test_only_verified_same_scope_references_can_be_counted(self):
        for mutation in ('unverified', 'orphan', 'cross_niche', 'unit', 'conflict', 'literal', 'missing_ref'):
            data = fixture(); obs = data['research_observations']
            if mutation == 'unverified':
                obs['sample'][0]['verified'] = False
            elif mutation == 'orphan':
                obs['patterns'][0]['ad_ids'] = ['missing']
            elif mutation == 'cross_niche':
                obs['sample'][0]['scope'] = 'cross_niche'
            elif mutation == 'unit':
                obs['sampling_unit'] = 'ideas'
            elif mutation == 'conflict':
                obs['sample'][1]['reference'] = 'https://example.test/different'
            elif mutation == 'literal':
                obs['sample'][0]['ad_id'] = ' 0001'
            else:
                obs['sample'][0]['reference'] = 'n/v'
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                normalizar_breakthrough(data)

    def test_visual_format_unknown_without_visual_review_not_transcript(self):
        data = fixture(); obs = data['research_observations']
        obs['sample'][0]['transcript'] = 'Synthetic spoken description of a desk.'
        obs['sample'][1]['transcript'] = obs['sample'][0]['transcript']
        obs['patterns'][0]['dimension'] = 'visual_format'
        obs['patterns'][0]['label'] = 'GRWM'
        pattern = normalizar_breakthrough(data)['research_observations']['patterns'][0]
        self.assertEqual(pattern['status'], 'unknown')
        self.assertIsNone(pattern['count'])
        self.assertEqual(pattern['denominator'], 0)
        self.assertEqual(pattern['unknown_count'], 2)
        for row in obs['sample']:
            row.update(visual_verified=True, visual_reference='https://example.test/frame/' + row['ad_id'])
        pattern = normalizar_breakthrough(data)['research_observations']['patterns'][0]
        self.assertEqual((pattern['status'], pattern['count'], pattern['denominator']), ('observed', 1, 2))

    def test_mixed_visual_coverage_menu_and_audit(self):
        import human_delivery as h
        data = fixture(); obs = data['research_observations']
        for row in obs['sample']:
            if row['ad_id'] == '0001':
                row.update(visual_verified=True, visual_reference='https://example.test/frame/0001')
        obs['sample'].append({'ad_id': '0003', 'scope': 'niche',
                              'reference': 'https://example.test/ad/0003', 'verified': True,
                              'visual_verified': True, 'visual_reference': 'https://example.test/frame/0003'})
        obs['patterns'].append({'pattern_id': 'P2', 'dimension': 'visual_format',
                                'label': 'Desk demonstration', 'ad_ids': ['0001', '0002', '0002']})
        before = copy.deepcopy(data)
        normalized = normalizar_breakthrough(data)
        visual = normalized['research_observations']['patterns'][1]
        self.assertEqual((visual['count'], visual['denominator'], visual['unknown_count']), (1, 2, 1))
        self.assertEqual(visual['ad_ids'], ['0001'])
        self.assertEqual(visual['unverified_ad_ids'], ['0002'])
        rows = h.menu_rows(data)
        self.assertEqual(rows[0][2], '1/3 unique ads')
        self.assertNotIn('unknown visual:', rows[0][3])
        self.assertEqual(rows[1][2], '1/2 unique ads')
        self.assertIn('unknown visual: 1', rows[1][3])
        self.assertNotIn('0002', rows[1][4])
        self.assertEqual(data, before)

    def test_hypotheses_cannot_become_frequencies_or_author_decisions(self):
        data = fixture()
        data['author_decisions'] = {'concept': 'My literal concept', 'format': 'My format',
                                    'production': 'My production', 'status': 'confirmed_by_author',
                                    'source': 'Explicit synthetic author request'}
        got = normalizar_breakthrough(data)
        self.assertEqual(got['author_decisions'], data['author_decisions'])
        for changes in ({'status': 'observed'}, {'observation_ids': ['missing']}, {'count': 20}):
            bad = copy.deepcopy(data); bad['hypotheses'][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                normalizar_breakthrough(bad)
        bad = fixture(); bad['author_decisions'] = {'format': 'AI-selected mirror scene'}
        with self.assertRaises(ValueError):
            normalizar_breakthrough(bad)

    def test_workbook_serializes_observations_separately_preserves_authorship(self):
        import tempfile
        import montar_planilha as m
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as td:
            base, out = Path(td) / 'base.xlsx', Path(td) / 'out.xlsx'
            spec = {'produto': 'Notebook', 'data_consulta': '2026-01-01'}
            wb = m.montar(spec, base)
            wb['B-E Padrões do nicho']['E5'] = 'Author-filled concept; do not rewrite'
            wb.save(base); wb.close()
            original = base.read_bytes()
            spec['breakthrough'] = fixture()
            m.montar(spec, out, base=base).close()
            wb = load_workbook(out)
            self.assertEqual(wb['B-E Padrões do nicho']['E5'].value, 'Author-filled concept; do not rewrite')
            observed = str(list(wb['B-E Padrões do nicho'].values))
            hypotheses = str(list(wb['F - Big ideas + lacuna'].values))
            self.assertIn('research_observations', observed)
            self.assertIn('unique_ad_id', observed)
            self.assertIn('0001', [c.value for row in wb['B-E Padrões do nicho'] for c in row])
            self.assertNotIn('H19', observed)
            self.assertIn('hypotheses', hypotheses)
            self.assertIn('H19', hypotheses)
            self.assertEqual(base.read_bytes(), original)
            wb.close()

    def test_human_layer_starts_with_observed_patterns_not_idea_menu(self):
        import tempfile
        import human_delivery as h
        from openpyxl import Workbook, load_workbook
        data = fixture()
        data['research_summary'] = {'voc': 'Synthetic neutral and positive routines, alongside frustrations.',
                                    'audience': 'Notebook users in the sample; not all buyers.',
                                    'awareness_proposal': 'Proposed solution-aware; review counterexamples.'}
        rows = h.menu_rows(data)
        self.assertEqual(len(rows), 1)
        self.assertIn('1/2', str(rows))
        self.assertNotIn('20', str(rows))
        with tempfile.TemporaryDirectory() as td:
            base, out = Path(td) / 'base.xlsx', Path(td) / 'out.xlsx'
            wb = Workbook(); wb.active['A1'] = 'Preserve author'; wb.save(base); wb.close()
            h.build_human_layer(base, out, data)
            wb = load_workbook(out)
            self.assertIsNone(wb['Ângulos para escolher']['B3'].value)
            self.assertIn('Padrões observados', wb['Ângulos para escolher']['A1'].value)
            self.assertIn('solution-aware', str(list(wb['Mapa para escrever'].values)))
            self.assertIn('pendente', str(list(wb['Brief do anúncio'].values)))
            self.assertEqual(wb['Sheet']['A1'].value, 'Preserve author')
            wb.close()

    def test_external_brief_requires_author_choices_before_test_hypothesis(self):
        from human_delivery import render_external_brief
        sections = {'Psychology': 'Observation: readers mention calm routines. Choice: author chose planning. Hypothesis: planning may resonate.',
                    'Production': 'Author chose a desk demonstration; no efficacy claim.',
                    'CTA': 'Test: measure qualified visits, not assumed purchases.'}
        with self.assertRaises(ValueError):
            render_external_brief(sections)
        decisions = {'status': 'confirmed_by_author', 'source': 'Synthetic explicit request',
                     'concept': 'Planning', 'format': 'Desk demonstration', 'production': 'Hands at a desk'}
        text = render_external_brief(sections, author_decisions=decisions)
        self.assertIn('## Production', text)
        self.assertLess(text.index('Choice:'), text.index('Hypothesis:'))
        for bad in ({}, dict(decisions, status='suggested'), dict(decisions, format='')):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                render_external_brief(sections, author_decisions=bad)

    def test_external_brief_rejects_placeholder_choices_and_source(self):
        from human_delivery import render_external_brief
        sections = {'Psychology': 'Observation: readers mention calm routines. Choice: author chose planning. Hypothesis: planning may resonate.',
                    'Production': 'Author chose a desk demonstration.',
                    'CTA': 'Test: measure qualified visits.'}
        decisions = {'status': 'confirmed_by_author', 'source': 'Synthetic explicit request',
                     'concept': 'Planning', 'format': 'Desk demonstration', 'production': 'Hands at a desk'}
        for field in ('concept', 'format', 'production', 'source'):
            for sentinel in ('n/v', 'unknown', 'To be defined', 'pending'):
                for value in (sentinel, sentinel.upper(), '  ' + sentinel.swapcase() + '  '):
                    with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                        render_external_brief(sections, author_decisions=dict(decisions, **{field: value}))
        before = copy.deepcopy(decisions)
        sections['Production'] = 'Choice: ' + decisions['production']
        self.assertIn(sections['Production'], render_external_brief(sections, author_decisions=decisions))
        self.assertEqual(decisions, before)

    def test_menu_visual_coverage_only_labels_visual_patterns(self):
        from human_delivery import menu_rows
        data = fixture()
        obs = data['research_observations']
        for row in obs['sample'][:2]:
            row.update(visual_verified=True, visual_reference='https://example.test/frame/0001')
        obs['patterns'].append({'pattern_id': 'P2', 'dimension': 'visual_format',
                                'label': 'Desk demonstration', 'ad_ids': ['0001', '0002']})
        rows = menu_rows(data)
        self.assertEqual(rows[0][2], '1/2 unique ads')
        self.assertEqual(rows[0][3], 'observed / niche')
        self.assertEqual(rows[1][2], '1/1 unique ads')
        self.assertEqual(rows[1][3], 'observed / niche; unknown visual: 1')

    def test_normalization_is_idempotent_and_keeps_unknown_visual_audit(self):
        data = fixture(); obs = data['research_observations']
        obs['patterns'][0]['dimension'] = 'visual_format'
        first = normalizar_breakthrough(data)
        self.assertEqual(normalizar_breakthrough(first), first)

    def test_guidance_and_generated_title_do_not_turn_samples_into_market_claims(self):
        import tempfile
        import montar_planilha as m
        for name in ('SKILL.md', 'references/brief.md', 'references/regras.md',
                     'references/ux-brief-externo.md', 'references/breakthrough.md'):
            self.assertIn('research_observations', (SCRIPTS.parent / name).read_text(), name)
        for name in ('sintetizador', 'classificador-referencias', 'varredor-meta',
                     'coletor-voz-cliente', 'pesquisador-produto'):
            self.assertIn('research_observations', (ROOT / '.claude/agents' / (name + '.md')).read_text(), name)
        with tempfile.TemporaryDirectory() as td:
            wb = m.montar({'produto': 'Notebook', 'data_consulta': '2026-01-01'}, Path(td) / 'test.xlsx')
            self.assertNotIn('ninguém neste nicho', wb['F - Big ideas + lacuna']['A1'].value)
            wb.close()


if __name__ == '__main__':
    unittest.main()
