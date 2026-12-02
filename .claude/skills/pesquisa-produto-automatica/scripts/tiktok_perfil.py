#!/usr/bin/env python3
"""Lê o perfil TikTok de uma marca (os vídeos que ela sobe para rodar como anúncio) e resume o que há nele.

Uso:
  python3 tiktok_perfil.py @perfil PASTA_SAIDA [--baixar 12] [--top 8] [--termo "fair-to-light"]

- Sem login: `yt-dlp --flat-playlist` lista os vídeos públicos do perfil (id, legenda, duração, visualizações, data).
- Grava PASTA/perfil.json (lista bruta) e PASTA/resumo.json:
  vídeos por mês, famílias de legenda (mesmo começo de texto), duração (mediana, >60 s, >120 s),
  visualizações (mediana, máximo), os mais vistos e quantas legendas contêm cada --termo.
- --baixar N: baixa N vídeos em PASTA/videos/tt_ID.mp4 (+ .info.json): os --top mais vistos e o resto
  do lote mais recente (os mais vistos dele). Depois transcreva cada um com transcrever.py.
- Leitura: muitos vídeos com legenda de anúncio e poucas visualizações (mediana baixa) indicam posts
  publicados para rodar como anúncio (Spark Ads). Visualizações do post não são resultado de venda.
"""
import argparse
import collections
import datetime
import json
import os
import statistics
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("perfil")
    ap.add_argument("pasta")
    ap.add_argument("--baixar", type=int, default=0)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--termo", action="append", default=[])
    a = ap.parse_args()
    os.makedirs(a.pasta, exist_ok=True)
    perfil = a.perfil.lstrip("@")
    url = "https://www.tiktok.com/@" + perfil
    bruto = subprocess.run(["yt-dlp", "--flat-playlist", "-J", url], capture_output=True, text=True)
    if bruto.returncode != 0 or not bruto.stdout.strip():
        sys.exit("yt-dlp não listou o perfil: " + bruto.stderr[-500:])
    dados = json.loads(bruto.stdout)
    with open(os.path.join(a.pasta, "perfil.json"), "w") as f:
        json.dump(dados, f, ensure_ascii=False)
    e = dados.get("entries") or []
    if not e:
        sys.exit("perfil sem vídeos públicos")
    leg = lambda x: (x.get("title") or "").strip()  # noqa: E731
    mes = lambda x: datetime.datetime.utcfromtimestamp(x["timestamp"]).strftime("%Y-%m") if x.get("timestamp") else "n/v"  # noqa: E731
    dur = [x["duration"] for x in e if x.get("duration")]
    vis = [x.get("view_count") or 0 for x in e]
    resumo = {
        "perfil": url,
        "lido_em": datetime.date.today().isoformat(),
        "videos": len(e),
        "por_mes": dict(sorted(collections.Counter(mes(x) for x in e).items())),
        "familias_de_legenda": collections.Counter(leg(x)[:60] for x in e).most_common(15),
        "duracao": {"mediana_s": statistics.median(dur) if dur else None,
                    "acima_60s": sum(d > 60 for d in dur), "acima_120s": sum(d > 120 for d in dur)},
        "visualizacoes": {"mediana": statistics.median(vis), "maximo": max(vis)},
        "termos": {t: sum(t.lower() in leg(x).lower() for x in e) for t in a.termo},
        "mais_vistos": [{"id": x["id"], "url": x.get("url"), "views": x.get("view_count"), "duracao": x.get("duration"),
                         "mes": mes(x), "legenda": leg(x)[:120]}
                        for x in sorted(e, key=lambda x: -(x.get("view_count") or 0))[:15]],
    }
    with open(os.path.join(a.pasta, "resumo.json"), "w") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: resumo[k] for k in ("videos", "por_mes", "duracao", "visualizacoes", "termos")}, ensure_ascii=False))

    if a.baixar:
        top = sorted(e, key=lambda x: -(x.get("view_count") or 0))[:min(a.top, a.baixar)]
        ids = {x["id"] for x in top}
        ultimo = max(mes(x) for x in e)
        resto = sorted([x for x in e if mes(x) == ultimo and x["id"] not in ids], key=lambda x: -(x.get("view_count") or 0))
        amostra = top + resto[:a.baixar - len(top)]
        lista = os.path.join(a.pasta, "amostra.txt")
        with open(lista, "w") as f:
            f.write("\n".join("https://www.tiktok.com/@%s/video/%s" % (perfil, x["id"]) for x in amostra) + "\n")
        os.makedirs(os.path.join(a.pasta, "videos"), exist_ok=True)
        subprocess.run(["yt-dlp", "-q", "--no-warnings", "-a", lista, "--write-info-json",
                        "-o", os.path.join(a.pasta, "videos", "tt_%(id)s.%(ext)s")])
        print("baixados:", len([n for n in os.listdir(os.path.join(a.pasta, "videos")) if n.endswith(".mp4")]))


if __name__ == "__main__":
    main()
