#!/usr/bin/env python3
"""Banco de ganchos da LEGENDA: a primeira frase do texto do post de cada anúncio relevante, agrupada por texto.

Uso:  python3 banco_ganchos.py pesquisas/[produto]/meta.json --data AAAA-MM-DD
                               [--top 60] [--saida pesquisas/[produto]/ganchos.json]

Para cada gancho (1ª frase da copy, normalizada só para agrupar; o texto guardado é o original):
anúncios, marcas, dias máximos e até 5 IDs. Ordem: mais marcas → mais anúncios → mais dias.
Sai pronto para a aba "Banco de ganchos" (abas.ganchos.linhas); quem classifica tipo de copy,
estado emocional, público e frase de poder é o agente, lendo cada gancho. Gancho visual fica n/v
até alguém ver o frame. A copy é a 1ª frase ESCRITA; em vídeo, o gancho falado pode ser outro.

Plano B do ganchos_falados.py (sem whisper ou sem vídeo): o gancho falado fica n/v e a legenda vai na
coluna `legenda`. Legenda repetida não é anúncio repetido: marcas sobem dezenas de vídeos DIFERENTES com a mesma legenda.
Por isso cada grupo conta também `n_criativos` (capas distintas, campo `midia` do varrer_meta.mjs).
Muitos anúncios com poucos criativos = o mesmo vídeo rodando em vários IDs; muitos criativos = só a
legenda se repete, e a fala de cada vídeo precisa da transcrição. Sem `midia` (coleta antiga) = n/v.
"""
import argparse
import json
import re
import unicodedata
from collections import defaultdict
from datetime import date

FIM_FRASE = re.compile(r"(?<=[.!?…])\s+|\n+")


def primeira_frase(texto, max_chars=220):
    t = (texto or "").strip()
    if not t:
        return ""
    f = FIM_FRASE.split(t, maxsplit=1)[0].strip()
    return f if len(f) <= max_chars else f[:max_chars].rsplit(" ", 1)[0] + "…"


def chave(f):
    s = unicodedata.normalize("NFKD", f.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def criativos(g):
    """Criativos distintos com esta legenda; n/v se nenhum anúncio do grupo tem `midia`."""
    if not g["midias"]:
        return "n/v"
    n = len(g["midias"])
    return f"{n}+ (sem capa: {g['sem_midia']})" if g["sem_midia"] else n


def banco(meta, hoje, top=60):
    grupos = defaultdict(lambda: {"ids": [], "marcas": set(), "midias": set(), "sem_midia": 0, "dias_max": 0,
                                  "texto": ""})
    vistos = set()
    for a in meta.get("anuncios", []):
        i = str(a.get("id", ""))
        if a.get("relevante") is False or not i or i in vistos:
            continue
        vistos.add(i)
        f = primeira_frase(a.get("texto"))
        k = chave(f)
        if len(k) < 8:
            continue
        g = grupos[k]
        g["texto"] = g["texto"] or f
        g["ids"].append(i)
        g["marcas"].add(a.get("pagina") or "n/v")
        m = a.get("midia")
        if m and m != "n/v":
            g["midias"].add(m)
        else:
            g["sem_midia"] += 1
        try:
            g["dias_max"] = max(g["dias_max"], (hoje - date.fromisoformat(str(a.get("inicio"))[:10])).days)
        except ValueError:
            pass
    ordem = sorted(grupos.values(), key=lambda g: (-len(g["marcas"]), -len(g["ids"]), -g["dias_max"]))
    linhas = [{"gancho": "n/v (fala não ouvida)", "legenda": f"“{g['texto']}”", "id": g["ids"][0], "ids": g["ids"][:5],
               "marcas_nomes": ", ".join(sorted(g["marcas"])), "n_anuncios": len(g["ids"]),
               "n_marcas": len(g["marcas"]), "n_criativos": criativos(g), "dias_max": g["dias_max"],
               "gancho_visual": "n/v"}
              for g in ordem[:top]]
    return {"data_consulta": hoje.isoformat(), "anuncios_lidos": len(vistos), "ganchos_distintos": len(grupos),
            "linhas": linhas}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meta")
    ap.add_argument("--data", required=True)
    ap.add_argument("--top", type=int, default=60)
    ap.add_argument("--saida")
    a = ap.parse_args()
    with open(a.meta, encoding="utf-8") as fh:
        r = banco(json.load(fh), date.fromisoformat(a.data), a.top)
    if a.saida:
        with open(a.saida, "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
    print(f"{r['anuncios_lidos']} anúncios → {r['ganchos_distintos']} ganchos distintos; {len(r['linhas'])} no banco")
