"""Abas novas (Comece aqui, Banco de ganchos…), funil da coleta e contagem da VOC. Dados sintéticos."""
import json
import os
import sys
import tempfile
import unittest
from datetime import date

RAIZ = os.path.join(os.path.dirname(__file__), "..", ".claude", "skills", "pesquisa-produto-automatica", "scripts")
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "voz_cliente"))

import banco_ganchos  # noqa: E402
import contar  # noqa: E402
import funil_coleta  # noqa: E402
import montar_planilha  # noqa: E402

META = {"anuncios": [
    {"id": "100000000000001", "pagina": "Marca A", "inicio": "2026-01-01", "texto": "Tired of waking up at 3am? Try it.",
     "relevante": True},
    {"id": "100000000000002", "pagina": "Marca A", "inicio": "2026-11-01", "texto": "Tired of waking up at 3AM? New.",
     "relevante": True, "concorrente_direto": True},
    {"id": "100000000000003", "pagina": "Marca B", "inicio": "2026-02-01", "texto": "Tired of waking up at 3am!",
     "relevante": True},
    {"id": "100000000000003", "pagina": "Marca B", "inicio": "2026-02-01", "texto": "duplicado", "relevante": True},
    {"id": "100000000000004", "pagina": "Clínica", "inicio": "2026-02-01", "texto": "Book a visit.",
     "relevante": False, "motivo_descarte": "telemedicina"},
]}
HOJE = date(2026, 12, 9)


class TestFunil(unittest.TestCase):
    def test_numeros(self):
        f = funil_coleta.funil(json.loads(json.dumps(META)), HOJE)
        self.assertEqual((f["coletados"], f["ids_repetidos_ignorados"], f["relevantes"], f["descartados"]), (4, 1, 3, 1))
        self.assertEqual(f["candidatos"], 2)
        self.assertEqual(f["de_concorrentes_diretos"], 1)
        self.assertEqual(f["concentracao"]["maior_pagina"], "Marca A")
        self.assertTrue(f["concentracao"]["aviso"])
        self.assertEqual(f["linhas_comece_aqui"][0]["numero"], 4)


class TestGanchos(unittest.TestCase):
    def test_agrupa_por_texto(self):
        b = banco_ganchos.banco(META, HOJE)
        g = b["linhas"][0]
        self.assertEqual((g["n_anuncios"], g["n_marcas"]), (3, 2))
        self.assertEqual(g["gancho_visual"], "n/v")
        self.assertIsInstance(g["id"], str)
        self.assertEqual(g["n_criativos"], "n/v")  # coleta sem `midia`

    def test_mesma_legenda_videos_diferentes(self):
        meta = {"anuncios": [{"id": str(100000000000010 + i), "pagina": "Marca A", "inicio": "2026-01-01",
                              "texto": "Same caption for every video.", "midia": m}
                             for i, m in enumerate(["v1.jpg", "v2.jpg", "v3.jpg", "v1.jpg", "n/v"])]}
        g = banco_ganchos.banco(meta, HOJE)["linhas"][0]
        self.assertEqual(g["n_anuncios"], 5)
        self.assertEqual(g["n_criativos"], "3+ (sem capa: 1)")


class TestContar(unittest.TestCase):
    REGS = [{"texto": "I wake up at 3am every night", "permalink": "https://x/1", "fonte": "reddit"},
            {"texto": "3 AM again, magnesium glycinate did nothing", "permalink": "https://x/2", "fonte": "tiktok"},
            {"texto": "magnesium glycinate helped me", "permalink": "https://x/3", "fonte": "youtube"}]

    def test_temas(self):
        r = contar.temas(iter(self.REGS), {"3h": [r"\b3 ?am\b"], "Magnésio": ["magnesium"]})
        self.assertEqual(r["comentarios_lidos"], 3)
        self.assertEqual({l["tema"]: l["comentarios"] for l in r["linhas"]}, {"3h": 2, "Magnésio": 2})

    def test_termos(self):
        r = contar.termos(iter(self.REGS), minimo=2)
        self.assertIn("magnesium glycinate", [l["termo"] for l in r["linhas"]])


class TestAbasNovas(unittest.TestCase):
    def test_monta(self):
        from openpyxl import load_workbook
        montar_planilha.avisos.clear()
        spec = {"produto": "X", "data_consulta": "2026-12-09", "abas": {
            "transcricoes": {"linhas": [{"id": "100000000000001", "cobertura": "ok", "aterrissagem": "a"}]},
            "comece_aqui": {"rotas": [{"rota": "1", "quem": "Q", "tese": "passa no gate"}],
                            "assistir": [{"id": "100000000000001"}], "numeros": [{"etapa": "e", "numero": 1}]},
            "ganchos": {"linhas": [{"gancho": "g", "id": "100000000000001", "tipo_copy": "Pergunta"}]},
            "publicos": {"linhas": [{"publico": "P"}], "blocos": [
                {"titulo": "Sofisticação do mercado", "colunas": [["leitura", "Leitura"]], "linhas": [{"leitura": "l"}]}]},
        }}
        with tempfile.TemporaryDirectory() as d:
            saida = os.path.join(d, "t.xlsx")
            montar_planilha.montar(spec, saida)
            wb = load_workbook(saida)
        self.assertEqual(wb.sheetnames[0], "0 - Comece aqui")
        self.assertEqual(wb.sheetnames[1:3], ["Produto X", "A - Anúncios de referência"])
        self.assertIn("Banco de ganchos", wb.sheetnames)
        self.assertNotIn("Orgânico do nicho", wb.sheetnames)
        self.assertEqual(wb["Banco de ganchos"]["C5"].value, "https://www.facebook.com/ads/library/?id=100000000000001")
        self.assertEqual(wb["Banco de ganchos"]["N5"].fill.fgColor.rgb, montar_planilha.AMARELO)
        self.assertEqual(wb["Transcrições"]["W4"].value, "Frase de aterrissagem (logo após o gancho)")
        self.assertTrue(any("jargão" in a and "gate" in a for a in montar_planilha.avisos))


if __name__ == "__main__":
    unittest.main()
