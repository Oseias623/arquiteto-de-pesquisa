"""Offline: conteúdo SINTÉTICO, não pesquisa, recomendação ou performance real."""
import copy
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".claude/skills/pesquisa-produto-automatica"
sys.path.insert(0, str(SKILL / "scripts"))
import montar_planilha as renderer
from openpyxl import load_workbook


PRIORITY_COLUMNS = [
    ["publico", "Público / situação"], ["prioridade", "Prioridade e motivo"],
    ["evidencia", "Evidência e fonte"], ["interpretacao", "Interpretação e limite"],
    ["acao", "Implicação na comunicação"],
    ["revisao", "Alternativa e dado que mudaria a prioridade"],
]
BATCH_COLUMNS = [
    ["vaga", "Vaga / público"], ["comparacao", "Comparação disponível"],
    ["hipotese", "Hipótese distinta"], ["delta", "Variação ou conceito: o que muda"],
    ["justificativa", "Por que esta vaga / função justificada"],
    ["aprendizado", "Aprendizado incremental"], ["evidencia", "Evidência, limites e pendências"],
]


def synthetic_spec(requested_batch=False):
    """Mapeamento literal documentado; não gera conteúdo com LLM."""
    evidence = "SINTÉTICO: caso de organização de oficina; https://example.invalid/caso"
    action = ("SINTÉTICO: mostrar checklist → capacidade de conferir etapas → autonomia do comprador. "
              "Objeção sobre retrabalho: explicar a conferência, não prometer redução sem estudo. "
              "Caso de oficina, um ciclo observado, sem atribuição causal nem generalização.")
    spec = {"produto": "Serviço SINTÉTICO", "data_consulta": "2026-01-01", "abas": {
        "comece_aqui": {"rotas": [{
            "rota": "1", "quem": "Oficina SINTÉTICA", "consciencia": "Da solução",
            "ideia": "Hipótese de autonomia", "tese": "SINTÉTICO: priorizar autonomia; " + action,
            "provas": evidence, "formato": "n/v", "destino": "https://example.invalid/oferta — "
            "SINTÉTICO: checklist incluído; prazo, escassez e garantia não verificados.",
            "derruba": "SINTÉTICO: prefere delegar; falta verificar benefício.", "sua_escolha": "",
        }], "limites": [{"limite": "SINTÉTICO: sem dados de conta; não inferir performance."}]},
        "publicos": {"linhas": [{
            "publico": "Oficina SINTÉTICA", "situacao": "Organiza uma nova equipe",
            "consciencia": "Da solução", "dores": "n/v", "desejo": "Autonomia para coordenar",
            "crencas": "Conferir etapas ajuda a equipe", "ja_tentou": "n/v", "inimigo": "n/v",
            "provas": evidence, "n_frases": 1, "serve": "Adaptar", "sua_leitura": "",
        }], "blocos": [{"titulo": "Prioridades e implicações na comunicação",
            "colunas": PRIORITY_COLUMNS, "linhas": [{
                "publico": "Oficina SINTÉTICA", "prioridade": "SINTÉTICO: investigar pela adequação do checklist",
                "evidencia": evidence, "interpretacao": "SINTÉTICO: autonomia pode importar; fonte única",
                "acao": action, "revisao": "SINTÉTICO: adiar delegação; verificar preferência por serviço completo",
            }]}]},
    }, "breakthrough": {"schema_version": "2.0", "evidencias": [], "claims": [],
                          "decisoes": [], "author_decisions": {}}}
    if requested_batch:
        # Duas vagas do mesmo público, sem quotas de funções e sem produção escolhida.
        spec["abas"]["publicos"]["blocos"].append({
            "titulo": "Leitura da leva solicitada", "colunas": BATCH_COLUMNS, "linhas": [
                {"vaga": "SINTÉTICO: oficina / A", "comparacao": "Peça A fornecida no cenário",
                 "hipotese": "Ordem da prova esclarece a conferência?", "delta": "Variação: ordem da prova",
                 "justificativa": "Aprofundar dúvida existente, não performance",
                 "aprendizado": "Clareza da prova; métrica e escolha autoral pendentes", "evidencia": evidence},
                {"vaga": "SINTÉTICO: oficina / B", "comparacao": "Argumento de autonomia da peça A",
                 "hipotese": "Delegação é preferível à autonomia?", "delta": "Novo conceito: delegação vs autonomia",
                 "justificativa": "Explorar argumento rival, não preencher quota",
                 "aprendizado": "Preferência entre argumentos; não isola cada elemento", "evidencia": evidence},
            ]})
    return spec


class SynthesisDeliveryTests(unittest.TestCase):
    def test_documented_block_columns_match_fixture(self):
        reference = (SKILL / "references/research-observations.md").read_text()
        columns = [json.loads(s) for s in re.findall(r'`colunas` = `(\[\[.*?\]\])`', reference)]
        self.assertIn(PRIORITY_COLUMNS, columns)
        self.assertIn(BATCH_COLUMNS, columns)

    def test_guidance_keeps_conditional_batch_and_experiment_distinction(self):
        reference = (SKILL / "references/research-observations.md").read_text()
        for text in ["Não gerar leva automaticamente", "Repetir público é válido", "não categorias obrigatórias",
                     "proteger resultado só com dados de conta", "Capacidade não garante resultado"]:
            self.assertIn(text, reference)
        brief = (SKILL / "references/brief.md").read_text()
        self.assertIn("variação controlada", brief)
        self.assertIn("teste de conceito", brief)
        synth = (ROOT / ".claude/agents/sintetizador.md").read_text()
        self.assertNotIn("desejo (a dor invertida)", synth)
        self.assertIn("evidência → interpretação → ação", synth)

    def test_route_limit_is_not_a_minimum_or_generated_batch(self):
        from openpyxl import Workbook
        for count in (0, 1, 3, 4):
            with self.subTest(count=count):
                wb = Workbook()
                aba = synthetic_spec()["abas"]["comece_aqui"]
                aba["rotas"] = aba["rotas"] * count
                renderer.avisos.clear()
                renderer.aba_comece(wb, {"_prod_art": "serviço SINTÉTICO"}, aba)
                self.assertEqual(bool(renderer.avisos), count > 3)
                ws = wb["0 - Comece aqui"]
                self.assertIn("até 3 rotas para considerar", ws["A1"].value)
                self.assertEqual(sum(c.value == "Oficina SINTÉTICA" for c in ws["B"]), count)
                wb.close()

    def test_workbook_readback_existing_tabs_and_authorship(self):
        for requested_batch in (False, True):
            with self.subTest(requested_batch=requested_batch), tempfile.TemporaryDirectory() as tmp:
                spec = synthetic_spec(requested_batch)
                original = copy.deepcopy(spec)
                output = Path(tmp) / "synthetic.xlsx"
                renderer.avisos.clear()
                renderer.montar(spec, str(output))
                wb = load_workbook(output)
                try:
                    self.assertEqual(wb.sheetnames, ["0 - Comece aqui", "Produto Serviço SINTÉTICO",
                        "A - Anúncios de referência", "Transcrições", "Candidatos (Biblioteca)", "Amostra concorrentes",
                        "B-E Padrões do nicho", "F - Big ideas + lacuna", "Voz do cliente",
                        "IA e o que travou", "Fontes", "Públicos e consciência"])
                    publics = wb["Públicos e consciência"]
                    cells = [c.value for row in publics for c in row]
                    self.assertEqual(publics["E4"].value, "Desejo (ganho / estado positivo)")
                    self.assertNotIn("dor dita do lado bom", publics["A2"].value)
                    for block in original["abas"]["publicos"]["blocos"]:
                        self.assertIn(block["titulo"], cells)
                        for row in block["linhas"]:
                            for value in row.values():
                                self.assertIn(value, cells)
                    self.assertEqual("Leitura da leva solicitada" in cells, requested_batch)
                    start = wb["0 - Comece aqui"]
                    for cell, key in [("E5", "tese"), ("F5", "provas"), ("H5", "destino"), ("I5", "derruba")]:
                        self.assertEqual(start[cell].value, original["abas"]["comece_aqui"]["rotas"][0][key])
                    for ws, coord in [(start, "J5"), (publics, "L5"),
                                      (wb["A - Anúncios de referência"], "I5"),
                                      (wb["F - Big ideas + lacuna"], "E5")]:
                        self.assertIn(ws[coord].value, (None, ""))
                    self.assertEqual(start["J5"].fill.fgColor.rgb, renderer.AMARELO)
                    self.assertEqual(publics["L5"].fill.fgColor.rgb, renderer.AMARELO)
                    self.assertEqual(spec["breakthrough"]["author_decisions"], {})
                    # Fixture de síntese, não coleta completa: avisos legados esperados.
                    self.assertEqual(renderer.avisos, [
                        "A - Anúncios de referência: 0 referências (mínimo 10)",
                        "Amostra concorrentes: quadro 'Concorrentes diretos' vazio",
                    ])
                finally:
                    wb.close()


if __name__ == "__main__":
    unittest.main()
