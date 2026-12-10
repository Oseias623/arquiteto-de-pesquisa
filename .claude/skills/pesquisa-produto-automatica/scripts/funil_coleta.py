#!/usr/bin/env python3
"""Funil da coleta da Meta: UMA fonte para todos os números que aparecem na entrega.

Uso:  python3 funil_coleta.py pesquisas/[produto]/meta.json --data AAAA-MM-DD [--corte 100]
                              [--saida pesquisas/[produto]/funil.json]

Lê o meta.json (varrer_meta.mjs + marcação relevante/motivo_descarte) e devolve, por código:
  - coletados (IDs únicos) → relevantes → ativos → candidatos (> corte dias) → de concorrentes diretos;
  - descartes por motivo;
  - por página: anúncios relevantes, % do total e dias máximos;
  - concentração: quanto da amostra relevante vem da maior página (aviso quando passa de 30%).
"linhas_comece_aqui" sai pronto para a aba 0 (bloco Números da coleta). Toda aba que citar
quantidade (IA e o que travou, B-E, Candidatos) usa estes números; se a aba tiver outro recorte,
diga qual na própria célula.
"""
import argparse
import collections
import json
from datetime import date


def dias(inicio, hoje):
    try:
        return (hoje - date.fromisoformat(str(inicio)[:10])).days
    except ValueError:
        return None


def funil(meta, hoje, corte=100):
    vistos, anuncios, duplicados = set(), [], 0
    for a in meta.get("anuncios", []):
        i = str(a.get("id", "")).strip()
        if not i or i in vistos:
            duplicados += 1
            continue
        vistos.add(i)
        anuncios.append(a)
    relev = [a for a in anuncios if a.get("relevante") is not False]
    sem_marcacao = sum(1 for a in anuncios if "relevante" not in a)
    ativos = [a for a in relev if a.get("status", "ativo") in ("ativo", "active", None)]
    for a in ativos:
        a["_dias"] = dias(a.get("inicio"), hoje)
    cand = [a for a in ativos if a["_dias"] is not None and a["_dias"] > corte]
    diretos = [a for a in relev if a.get("concorrente_direto")]
    descartes = collections.Counter(a.get("motivo_descarte") or "sem motivo" for a in anuncios
                                    if a.get("relevante") is False)
    por_pag = collections.defaultdict(list)
    for a in relev:
        por_pag[a.get("pagina") or "n/v"].append(a)
    paginas = sorted(({"pagina": p, "anuncios": len(v),
                       "pct": round(len(v) / len(relev), 3) if relev else 0,
                       "candidatos": sum(1 for a in v if a in cand),
                       "dias_max": max((a.get("_dias") or 0 for a in v), default=0)}
                      for p, v in por_pag.items()), key=lambda x: -x["anuncios"])
    maior = paginas[0] if paginas else None
    out = {
        "data_consulta": hoje.isoformat(), "corte_dias": corte,
        "coletados": len(anuncios), "ids_repetidos_ignorados": duplicados,
        "relevantes": len(relev), "sem_marcacao_de_relevancia": sem_marcacao,
        "descartados": sum(descartes.values()), "descartes_por_motivo": dict(descartes.most_common()),
        "ativos_relevantes": len(ativos), "candidatos": len(cand), "de_concorrentes_diretos": len(diretos),
        "paginas": len(paginas), "por_pagina": paginas,
        "concentracao": {"maior_pagina": maior["pagina"] if maior else None,
                         "pct": maior["pct"] if maior else 0,
                         "aviso": bool(maior and maior["pct"] > 0.30)},
    }
    out["linhas_comece_aqui"] = linhas(out)
    return out


def pct(x):
    return f"{round(x * 100)}%"


def linhas(f):
    ls = [
        {"etapa": "Anúncios coletados na Biblioteca", "numero": f["coletados"],
         "explicacao": f"IDs únicos de todas as buscas e páginas ({f['ids_repetidos_ignorados']} repetições ignoradas)."},
        {"etapa": "Relevantes para o produto", "numero": f["relevantes"],
         "explicacao": f"{f['descartados']} descartados por serem de outro produto ou nicho; motivos na aba IA e o que travou."},
        {"etapa": "Páginas (marcas) diferentes", "numero": f["paginas"],
         "explicacao": "Leia os padrões pensando em marcas, não só em anúncios: uma marca grande pesa muito."},
        {"etapa": f"Ativos há mais de {f['corte_dias']} dias (candidatos)", "numero": f["candidatos"],
         "explicacao": "Base da aba Candidatos. Tempo no ar é sinal para investigar, não prova de lucro."},
        {"etapa": "Anúncios dos concorrentes diretos", "numero": f["de_concorrentes_diretos"],
         "explicacao": "Base da aba Amostra concorrentes."},
    ]
    c = f["concentracao"]
    if c["maior_pagina"]:
        ls.append({"etapa": "Maior página da amostra", "numero": pct(c["pct"]),
                   "explicacao": f"{c['maior_pagina']} tem {pct(c['pct'])} dos anúncios relevantes."
                   + (" Padrão que só aparece nela é padrão dessa marca, não do nicho." if c["aviso"] else "")})
    return ls


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meta")
    ap.add_argument("--data", required=True, help="data da consulta AAAA-MM-DD")
    ap.add_argument("--corte", type=int, default=100)
    ap.add_argument("--saida")
    a = ap.parse_args()
    with open(a.meta, encoding="utf-8") as fh:
        r = funil(json.load(fh), date.fromisoformat(a.data), a.corte)
    txt = json.dumps(r, ensure_ascii=False, indent=1)
    if a.saida:
        with open(a.saida, "w", encoding="utf-8") as fh:
            fh.write(txt)
    resumo = {k: r[k] for k in ("coletados", "relevantes", "paginas", "candidatos", "de_concorrentes_diretos")}
    print(json.dumps(resumo, ensure_ascii=False), "| maior página:", r["concentracao"]["maior_pagina"],
          pct(r["concentracao"]["pct"]))
