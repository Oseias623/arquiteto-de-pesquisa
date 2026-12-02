#!/usr/bin/env python3
"""Lê os CSVs exportados do Planejador de palavras-chave do Google Ads e monta a aba da pesquisa.

Uso:
  python3 keyword_planner.py SAIDA.json CSV1 [CSV2 ...] --marca smooche --concorrente "prime prometics" --concorrente luxe
      [--publico mature --publico "over 50"] [--origem "Ideias a partir de X"]

- Aceita os dois formatos que o Planejador exporta ("Keyword Stats …csv"): o da tela de ideias e o do plano
  (este tem a coluna extra "Segmentation" e linhas de total por país, que são ignoradas). Arquivo em UTF-16 e
  separado por tab.
- Sem campanha ativa, o Google exporta um valor representativo da faixa (50, 500, 5000, 50000…). O script
  converte de volta para a faixa ("1 mil – 10 mil") e NUNCA trata o valor como número exato.
- Grupos: Marca (e "checagem de confiança" para review/legit/scam/complaint; "preço e alternativa" para
  discount/code/dupe), Concorrentes, Público e necessidade, Categoria (onde comprar / validar) e Categoria.
- Termo repetido entre arquivos: fica o do primeiro arquivo passado (passe primeiro a lista escolhida).
- Não interprete "∞" como ausência de buscas nem calcule a base anterior a partir de "+9.900%": sem os volumes
  históricos detalhados isso não é quantificável. Mostre sempre a variação de 3 meses junto da anual.
- Saída: JSON {"cabecalho": [...], "linhas": [...]} pronto para a aba "Google Ads — palavras-chave".
"""
import argparse
import csv
import io
import json

FAIXA = {0: "0 – 10", 50: "10 – 100", 500: "100 – 1 mil", 5000: "1 mil – 10 mil",
         50000: "10 mil – 100 mil", 500000: "100 mil – 1 mi", 5000000: "1 mi – 10 mi"}
CAB = ["Palavra-chave", "Grupo", "Buscas mensais (faixa do Google)", "Mudança em 3 meses", "Mudança em 1 ano",
       "Concorrência no leilão", "Lance topo da página — menor", "Lance topo da página — maior", "Moeda", "Origem da consulta"]


def ler(caminho):
    bruto = open(caminho, "rb").read()
    texto = bruto.decode("utf-16") if bruto[:2] in (b"\xff\xfe", b"\xfe\xff") else bruto.decode("utf-8-sig")
    linhas = texto.splitlines()
    periodo = linhas[1] if len(linhas) > 1 else ""
    r = list(csv.reader(io.StringIO("\n".join(linhas[2:])), delimiter="\t"))
    h = r[0]
    out = []
    for x in r[1:]:
        d = dict(zip(h, x))
        if not d.get("Keyword"):
            continue  # linhas de total por país/segmentação
        out.append(d)
    return periodo, out


def faixa(v):
    try:
        return FAIXA.get(int(float(v)), v)
    except (TypeError, ValueError):
        return "Não informado"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("saida")
    ap.add_argument("csvs", nargs="+")
    ap.add_argument("--marca", action="append", default=[])
    ap.add_argument("--concorrente", action="append", default=[])
    ap.add_argument("--publico", action="append", default=["mature", "older", "over 50", "aging", "wrinkle", "rosacea", "redness", "dark skin"])
    ap.add_argument("--origem", action="append", default=[], help="rótulo de cada CSV, na mesma ordem")
    a = ap.parse_args()

    def grupo(k):
        k = k.lower()
        if any(m.lower() in k for m in a.marca):
            if any(w in k for w in ["review", "legit", "scam", "complaint", "fake"]):
                return "Marca — checagem de confiança"
            if any(w in k for w in ["discount", "code", "coupon", "dupe", "promo"]):
                return "Marca — preço e alternativa"
            return "Marca"
        if any(c.lower() in k for c in a.concorrente):
            return "Concorrentes e outras marcas"
        if any(p.lower() in k for p in a.publico):
            return "Público e necessidade"
        if any(w in k for w in ["ulta", "sephora", "amazon", "target", "walmart", "near me", "reddit", "review", "work"]):
            return "Categoria — onde comprar / validar"
        return "Categoria"

    vistos, linhas, periodos = set(), [], []
    for i, c in enumerate(a.csvs):
        periodo, rows = ler(c)
        periodos.append(periodo)
        origem = a.origem[i] if i < len(a.origem) else c
        for d in rows:
            k = d["Keyword"]
            if k in vistos:
                continue
            vistos.add(k)
            tres = d.get("Three month change", d.get("Mudança em três meses", ""))
            ano = d.get("YoY change", d.get("Mudança YoY", ""))
            linhas.append([k, grupo(k), faixa(d.get("Avg. monthly searches")), tres,
                           ano,
                           d.get("Competition", ""), d.get("Top of page bid (low range)") or "—",
                           d.get("Top of page bid (high range)") or "—", d.get("Currency", ""), origem])
    ordem = list(FAIXA.values())[::-1]
    linhas.sort(key=lambda x: (x[1], ordem.index(x[2]) if x[2] in ordem else 99, x[0]))
    json.dump({"cabecalho": CAB, "linhas": linhas, "periodos": periodos}, open(a.saida, "w"), ensure_ascii=False, indent=1)
    print(len(linhas), "termos;", periodos)


if __name__ == "__main__":
    main()
