"""Offline, synthetic stationery/cleaning examples; no consumer collection."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / '.claude/skills/pesquisa-produto-automatica/scripts'
sys.path.insert(0, str(SCRIPTS / 'voz_cliente'))
sys.path.insert(0, str(SCRIPTS))
import filtrar


def record(i, text, **extra):
    return dict(id=i, fonte='youtube', texto=text, url='https://example.test/' + i,
                permalink='https://example.test/' + i, titulo='Notebook routines', **extra)


class SelectionTests(unittest.TestCase):
    def test_positive_without_pain_survives_competing_high_scores(self):
        positive = record('positive', 'I enjoy my notebook and the quiet time it gives me every morning.')
        noise = [record(str(i), f'My notebook is frustrating and I hate it. I wasted money {i}.', likes=999)
                 for i in range(10)]
        chosen, counts, lex = filtrar.filtrar(noise + [positive], ['notebook'], '', '', n=3)
        self.assertIn('positive', [r['id'] for r in chosen])
        c = next(r for r in chosen if r['id'] == 'positive')
        self.assertEqual(c['texto'], positive['texto'])
        self.assertEqual(c['schema_version'], '2.0')
        self.assertIn('satisfacao', c['diagnostico']['concept_tags'])
        self.assertEqual(c['pais'], 'n/v')
        for field in ('idioma', 'objeto', 'situacao', 'solucao_atual', 'acao_declarada', 'resultado_relatado', 'canal'):
            self.assertIn(field, c)
        self.assertIn('auditoria', counts)

    def test_context_relevance_without_emotional_score_and_audited_rejections(self):
        records = [record('p', 'I like the quiet pages and the smooth writing every morning.'),
                   record('x', 'I hate this so much and nothing works and I feel ashamed.', titulo_extra='unused')]
        records[1]['titulo'] = 'Unrelated cooking'
        chosen, counts, _ = filtrar.filtrar(records, ['notebook'], '', '')
        self.assertEqual([r['id'] for r in chosen], ['p'])
        self.assertIn('irrelevante', [r['motivo'] for r in counts['auditoria']])

    def test_missing_or_cross_channel_ids_do_not_destroy_distinct_evidence(self):
        a = record('same', 'My notebook is useful and I enjoy the pages every morning.')
        b = record('same', 'My notebook is pleasant and I am happy with the paper.')
        b['fonte'] = 'reddit'
        c = record('c', 'My notebook is nice but I prefer my other notebook for travel.')
        d = record('d', 'I finished two bottles of notebook glue and still use it daily.')
        c.pop('id'); d.pop('id')
        chosen, _, _ = filtrar.filtrar([a, b, c, d], ['notebook'], '', '')
        self.assertEqual(len(chosen), 4)
        self.assertEqual(len({r['evidence_id'] for r in chosen}), 4)

    def test_literal_and_counterexamples_are_not_diagnosed_as_abandonment(self):
        texts = ['I am happy with my other notebook and will not switch.',
                 'My notebook is useful but I prefer the other size.',
                 'I already finished 2 bottles of notebook glue but the binding is loose.',
                 'My notebook binding loosens no matter how much I keep my consistency.']
        raw = [record(str(i), t) for i, t in enumerate(texts)]
        original = copy.deepcopy(raw)
        chosen, _, _ = filtrar.filtrar(raw, ['notebook'], '', '')
        self.assertEqual({r['texto'] for r in chosen}, set(texts))
        self.assertEqual(raw, original)
        self.assertTrue(all(r['diagnostico']['inferencia'] == 'n/v' for r in chosen))


class ContractTests(unittest.TestCase):
    def test_unknown_support_is_blocked_and_malformed_support_rejected(self):
        from breakthrough import normalizar_breakthrough
        for support in ([], ['n/v'], ['unknown'], [''], ['  ']):
            data = {'schema_version': '2.0', 'claims': [{'claim_id': 'CL-001', 'suporte': support}]}
            self.assertEqual(normalizar_breakthrough(data)['claims'][0]['gate'], 'bloqueado_sem_suporte')
        for support in ('n/v', [None], {'document': 'unknown'}, [7]):
            with self.subTest(support=support), self.assertRaises(ValueError):
                normalizar_breakthrough({'schema_version': '2.0', 'claims': [{'claim_id': 'CL-001', 'suporte': support}]})
        result = normalizar_breakthrough({'schema_version': '2.0', 'claims': [{'claim_id': 'CL-001', 'suporte': ['Synthetic paper specification, revision 1']}]})
        self.assertEqual(result['claims'][0]['gate'], 'pendente_revisao_documental')

    def test_claim_is_not_proof_and_counterevidence_changes_gate(self):
        import montar_planilha as m
        self.assertTrue(callable(getattr(m, 'normalizar_breakthrough', None)), 'missing versioned contract')
        data = {'schema_version': '2.0',
                'evidencias': [{'evidence_id': 'VOC-001', 'texto': 'I finished 2 bottles of glue.'}],
                'claims': [{'claim_id': 'CL-001', 'declaracao': 'Official: stronger notebook binding',
                            'fonte': 'https://example.test/official', 'mecanismo': 'n/v', 'suporte': []}],
                'decisoes': [{'decision_id': 'D-001', 'pergunta': 'Was it early abandonment?',
                             'a_favor': [], 'contra': ['VOC-001'], 'hipotese_rival': 'failure despite use',
                             'consciencia': 'solution-aware', 'sofisticacao': 'n/v'}]}
        before = copy.deepcopy(data)
        result = m.normalizar_breakthrough(data)
        self.assertEqual(result['claims'][0]['gate'], 'bloqueado_sem_suporte')
        self.assertEqual(result['claims'][0]['mecanismo'], 'n/v')
        self.assertEqual(result['decisoes'][0]['gate'], 'revisar_contraprova')
        self.assertEqual(result['decisoes'][0]['sofisticacao'], 'n/v')
        self.assertEqual(data, before)
        data['decisoes'][0]['contra'] = ['invented']
        with self.assertRaises(ValueError):
            m.normalizar_breakthrough(data)


class WorkbookTests(unittest.TestCase):
    def test_increment_preserves_13_sheets_authorship_formulas_ids_and_dropdowns(self):
        import inspect
        import tempfile
        import hashlib
        import montar_planilha as m
        from openpyxl import load_workbook
        from openpyxl.worksheet.datavalidation import DataValidation
        self.assertIn('base', inspect.signature(m.montar).parameters)
        spec = {'produto': 'Notebook', 'marca': 'Paper', 'data_consulta': '2026-01-01', 'abas': {
            'voz_cliente': {'linhas': [{'frase': '=literal quote', 'tema': 'positive', 'fonte': 'https://example.test/q', 'sobre': 'Genérico'}]},
            'big_ideas': {'linhas': [{'item': 'candidate', 'sua_versao': 'Author’s words — do not rewrite'}]}}}
        with tempfile.TemporaryDirectory() as td:
            base, out = Path(td) / 'base.xlsx', Path(td) / 'out.xlsx'
            wb = m.montar(copy.deepcopy(spec), base)
            self.assertEqual(len(wb.sheetnames), 10)
            for name in ('G - New ideas', 'H - Fichas', 'I - Padrões'):
                ws = wb.create_sheet(name)
                m.texto(ws, 'A5', '0001234567890123456', forcar_texto=True)
                ws['B5'] = '=LEN(A5)'
                ws['J5'] = 'Minha versão literal!'
                ws['K6'] = ''
                ws.sheet_format.outlineLevelCol = 2
                ws.column_dimensions.max_outline = 2
                dv = DataValidation(type='list', formula1='"A,B"'); ws.add_data_validation(dv); dv.add('C5:C8')
            wb.save(base); wb.close()
            original_hash = hashlib.sha256(base.read_bytes()).hexdigest()
            before = load_workbook(base)
            spec['breakthrough'] = {'schema_version': '2.0', 'evidencias': [{'evidence_id': 'VOC-001', 'texto': '=literal quote'}],
                                    'claims': [{'claim_id': 'CL-001', 'declaracao': 'Official', 'suporte': []}],
                                    'decisoes': [{'decision_id': 'D-001', 'contra': ['VOC-001']}]}
            m.montar(spec, out, base=base).close()
            after = load_workbook(out)
            self.assertEqual(after.sheetnames, before.sheetnames)
            for ws in before:
                target = after[ws.title]
                self.assertEqual(ws.sheet_format.outlineLevelCol, target.sheet_format.outlineLevelCol)
                self.assertEqual(str(ws.data_validations), str(target.data_validations))
                for row in ws:
                    for cell in row:
                        got = target[cell.coordinate]
                        self.assertEqual((got.value, got.data_type, got.style_id, got.number_format),
                                         (cell.value, cell.data_type, cell.style_id, cell.number_format))
            self.assertEqual(after['Voz do cliente']['A5'].value, '=literal quote')
            self.assertEqual(after['Voz do cliente']['A5'].data_type, 's')
            self.assertEqual(after['F - Big ideas + lacuna']['E5'].value, 'Author’s words — do not rewrite')
            self.assertEqual(hashlib.sha256(base.read_bytes()).hexdigest(), original_hash)
            self.assertIn('bloqueado_sem_suporte', str(list(after['Produto Notebook'].values)))
            self.assertIn('revisar_contraprova', str(list(after['F - Big ideas + lacuna'].values)))
            with self.assertRaises(ValueError):
                m.montar(spec, base, base=base)
            with self.assertRaises(ValueError):
                m.montar(spec, out, base=base)
            before.close(); after.close()


class GuidanceTests(unittest.TestCase):
    def test_workers_share_versioned_contract_and_author_guardrails(self):
        for name in ('coletor-voz-cliente', 'pesquisador-produto', 'sintetizador', 'varredor-meta', 'classificador-referencias'):
            text = (ROOT / '.claude/agents' / (name + '.md')).read_text()
            self.assertIn('breakthrough.md', text, name)
        brief = (SCRIPTS.parent / 'references/brief.md').read_text()
        self.assertIn('concept_id', brief)
        self.assertIn('sofisticação', brief)
        self.assertIn('autoria', brief)


class IntegrationTests(unittest.TestCase):
    def test_real_collector_offline_and_filter_preserves_whitespace(self):
        import json
        import subprocess
        import tempfile
        raw = record('00042', '  I enjoy my notebook every morning.\nIt is worth it.  ')
        with tempfile.TemporaryDirectory() as td:
            brutos = Path(td) / 'brutos'; brutos.mkdir()
            (brutos / 'youtube.jsonl').write_text(json.dumps(raw) + '\n')
            result = subprocess.run([sys.executable, str(SCRIPTS / 'voz_cliente/coletar.py'),
                                     '--so-filtrar', '--sem-reddit', '--sem-tiktok', '--termos', 'notebook',
                                     '--saida', td], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            output = json.loads((Path(td) / 'candidatos.json').read_text())
            self.assertEqual(output['candidatos'][0]['texto'], raw['texto'])
            self.assertEqual(output['candidatos'][0]['id'], '00042')
            self.assertIn('auditoria', output['contagens'])
            self.assertTrue((Path(td) / 'relatorio.md').exists())

    def test_generated_guidance_is_not_confirmation_bias_and_headers_are_literal(self):
        import tempfile
        import montar_planilha as m
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'test.xlsx'
            spec = {'produto': 'Notebook', 'data_consulta': '2026-01-01', 'breakthrough': {
                'schema_version': '2.0', 'evidencias': [{'evidence_id': 'E1', '=UNTRUSTED()': 'literal'}]}}
            m.montar(spec, path).close()
            wb = load_workbook(path)
            self.assertNotIn('provar as lacunas', wb['Voz do cliente']['A1'].value)
            self.assertNotIn('Só use no anúncio o que está nesta aba', wb['Produto Notebook']['A2'].value)
            headers = [c for row in wb['Voz do cliente'] for c in row if c.value == '=UNTRUSTED()']
            self.assertEqual(len(headers), 1)
            self.assertEqual(headers[0].data_type, 's')
            wb.close()


if __name__ == '__main__':
    unittest.main()
