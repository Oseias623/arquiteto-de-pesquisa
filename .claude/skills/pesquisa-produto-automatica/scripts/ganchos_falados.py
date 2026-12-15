#!/usr/bin/env python3
"""Banco de ganchos FALADOS: transcreve só os primeiros segundos de cada vídeo diferente da coleta.

Uso:  python3 ganchos_falados.py pesquisas/[produto]/meta.json --data AAAA-MM-DD
                                 [--max 60] [--segundos 5] [--por-legenda 3]
                                 [--pasta pesquisas/[produto]/ganchos_audio] [--saida pesquisas/[produto]/ganchos.json]

Por quê: a legenda do post se repete em dezenas de vídeos diferentes; o gancho de verdade é o que o vídeo
FALA nos primeiros segundos. Este script ouve esse começo e agrupa os anúncios pela fala, não pela legenda.

Escolha dos vídeos (em série, um download por vez, só leitura):
- só anúncios relevantes em vídeo; um vídeo por criativo (`midia` do varrer_meta.mjs; sem `midia`, por ID);
- percorre as legendas na ordem do banco (mais marcas → mais anúncios → mais dias) e pega até
  --por-legenda vídeos diferentes de cada uma, até --max vídeos.
Cada vídeo: baixa da Biblioteca (mesmo caminho do transcrever.py), corta os primeiros --segundos de áudio e
roda o whisper. ~20 s por vídeo neste Mac (60 vídeos ≈ 20 min). Para no primeiro bloqueio da Meta (não insiste).

Saída: mesmo formato do banco_ganchos.py (abas.ganchos.linhas), agrupado pela FALA:
  gancho (fala 0–N s, verbatim) · legenda (1ª frase do post) · n_anuncios · n_criativos · n_marcas · dias_max.
Vídeo sem fala nos primeiros segundos = "(sem fala: só música/texto na tela)", gancho visual n/v.
Sem whisper-cli/modelo: sai com erro e o banco_ganchos.py (só legenda) continua valendo.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import banco_ganchos  # noqa: E402
import transcrever as tr  # noqa: E402

SEM_FALA = "(sem fala: só música/texto na tela)"


def dias(a, hoje):
    try:
        return (hoje - date.fromisoformat(str(a.get("inicio"))[:10])).days
    except ValueError:
        return 0


def escolher(meta, hoje, maximo, por_legenda):
    """Vídeos a ouvir: até `por_legenda` criativos por legenda, legendas na ordem do banco."""
    grupos, vistos = defaultdict(list), set()
    for a in meta.get("anuncios", []):
        i = str(a.get("id", ""))
        if a.get("relevante") is False or not i or i in vistos or a.get("formato") != "vídeo":
            continue
        vistos.add(i)
        grupos[banco_ganchos.chave(banco_ganchos.primeira_frase(a.get("texto")))].append(a)
    ordem = sorted(grupos.values(), key=lambda g: (-len({x.get("pagina") for x in g}), -len(g),
                                                   -max(dias(x, hoje) for x in g)))
    criativo = lambda a: a.get("midia") if a.get("midia") not in (None, "", "n/v") else "id:" + str(a["id"])
    escolhidos, usados = [], set()
    for g in ordem:
        n = 0
        for a in sorted(g, key=lambda x: -dias(x, hoje)):
            c = criativo(a)
            if c in usados or n >= por_legenda:
                continue
            usados.add(c)
            escolhidos.append(a)
            n += 1
            if len(escolhidos) >= maximo:
                return escolhidos, criativo
    return escolhidos, criativo


def ouvir(ad_id, pasta, segundos, modelo):
    """Baixa o vídeo do anúncio e transcreve os primeiros `segundos`. Devolve (texto, idioma)."""
    url = "https://www.facebook.com/ads/library/?id=%s" % ad_id
    wav = os.path.join(pasta, "meta_%s_%ss.wav" % (ad_id, segundos))
    for parcial in (1_500_000, None):  # começo do mp4 em SD; se o ffmpeg não ler, baixa inteiro
        mp4 = tr.baixar_meta(url, pasta, inicio_bytes=parcial)
        p = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-t", str(segundos), "-vn", "-ac", "1",
                            "-ar", "16000", "-c:a", "pcm_s16le", wav], capture_output=True, text=True)
        if p.returncode == 0 and os.path.isfile(wav) and os.path.getsize(wav) > 16000:
            break
    else:
        raise RuntimeError("ffmpeg (áudio): " + p.stderr.strip()[-300:])
    segs, lang = tr.transcrever(wav, modelo, "auto", os.path.join(pasta, "meta_%s_whisper" % ad_id),
                                audio_ctx=min(1500, segundos * 50 + 150))
    return " ".join(s["texto"] for s in segs).strip(), lang


def banco(meta, hoje, ouvidos, criativo, top=60):
    """Agrupa TODOS os anúncios relevantes pela fala do seu criativo (os não ouvidos ficam de fora)."""
    fala_do_criativo = {criativo(a): f for a, f in ouvidos}
    grupos = defaultdict(lambda: {"ids": [], "marcas": set(), "criativos": set(), "dias_max": 0, "texto": "",
                                  "legenda": ""})
    vistos = set()
    for a in meta.get("anuncios", []):
        i = str(a.get("id", ""))
        if a.get("relevante") is False or not i or i in vistos or criativo(a) not in fala_do_criativo:
            continue
        vistos.add(i)
        f = fala_do_criativo[criativo(a)] or SEM_FALA
        g = grupos[banco_ganchos.chave(f) or f]
        g["texto"] = g["texto"] or f
        g["legenda"] = g["legenda"] or banco_ganchos.primeira_frase(a.get("texto"))
        g["ids"].append(i)
        g["marcas"].add(a.get("pagina") or "n/v")
        g["criativos"].add(criativo(a))
        g["dias_max"] = max(g["dias_max"], dias(a, hoje))
    ordem = sorted(grupos.values(), key=lambda g: (g["texto"] == SEM_FALA, -len(g["marcas"]), -len(g["ids"]),
                                                   -g["dias_max"]))
    return [{"gancho": g["texto"] if g["texto"] == SEM_FALA else f"“{g['texto']}”",
             "legenda": f"“{g['legenda']}”" if g["legenda"] else "n/v",
             "id": g["ids"][0], "ids": g["ids"][:5], "marcas_nomes": ", ".join(sorted(g["marcas"])),
             "n_anuncios": len(g["ids"]), "n_criativos": len(g["criativos"]), "n_marcas": len(g["marcas"]),
             "dias_max": g["dias_max"], "gancho_visual": "n/v"} for g in ordem[:top]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meta")
    ap.add_argument("--data", required=True)
    ap.add_argument("--max", type=int, default=60, help="vídeos diferentes a ouvir (padrão 60)")
    ap.add_argument("--segundos", type=int, default=5, help="segundos iniciais transcritos (padrão 5)")
    ap.add_argument("--por-legenda", type=int, default=3, help="vídeos diferentes por legenda (padrão 3)")
    ap.add_argument("--modelo", default=os.environ.get("WHISPER_MODEL", "small"))
    ap.add_argument("--pasta", help="onde guardar vídeos e áudios (padrão: pasta temporária)")
    ap.add_argument("--saida")
    a = ap.parse_args()

    modelo = tr.modelo_path(a.modelo)
    if not tr.whisper_bin() or not modelo:
        sys.exit("whisper-cli ou modelo '%s' não encontrado: use o banco_ganchos.py (só legenda)" % a.modelo)
    hoje = date.fromisoformat(a.data)
    with open(a.meta, encoding="utf-8") as fh:
        meta = json.load(fh)
    pasta = os.path.abspath(a.pasta) if a.pasta else tempfile.mkdtemp(prefix="ganchos_falados_")
    os.makedirs(pasta, exist_ok=True)

    escolhidos, criativo = escolher(meta, hoje, a.max, a.por_legenda)
    t0, ouvidos, falhas = time.time(), [], []
    for n, ad in enumerate(escolhidos, 1):
        try:
            fala, _ = ouvir(ad["id"], pasta, a.segundos, modelo)
            ouvidos.append((ad, fala))
            print(f"[{n}/{len(escolhidos)}] {ad['id']}: {fala[:70] or SEM_FALA}", file=sys.stderr)
        except Exception as e:  # noqa: BLE001 — registrar e seguir; bloqueio da Meta encerra
            falhas.append({"id": ad["id"], "motivo": str(e)[:200]})
            print(f"[{n}/{len(escolhidos)}] {ad['id']}: falhou ({str(e)[:80]})", file=sys.stderr)
            if "HTTP 403" in str(e) or "HTTP 429" in str(e):
                falhas.append({"id": "-", "motivo": "Meta bloqueou: parei sem insistir"})
                break
        time.sleep(2)

    r = {"data_consulta": hoje.isoformat(), "fonte": "fala dos primeiros %d s (whisper)" % a.segundos,
         "videos_escolhidos": len(escolhidos), "videos_ouvidos": len(ouvidos), "falhas": falhas,
         "tempo_gasto_s": round(time.time() - t0), "linhas": banco(meta, hoje, ouvidos, criativo)}
    if a.saida:
        with open(a.saida, "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
    print(f"{len(ouvidos)} de {len(escolhidos)} vídeos ouvidos → {len(r['linhas'])} ganchos falados "
          f"em {r['tempo_gasto_s']} s; {len(falhas)} falhas")


if __name__ == "__main__":
    # A Meta exige curl_cffi; se este Python não tiver, reexecuta no Python do yt-dlp (uv), que tem.
    if os.environ.get("_TRANSCREVER_REEXEC") != "1":
        try:
            import curl_cffi  # noqa: F401
        except ImportError:
            if os.path.isfile(tr.YTDLP_PY):
                os.environ["_TRANSCREVER_REEXEC"] = "1"
                os.execv(tr.YTDLP_PY, [tr.YTDLP_PY, "-I", os.path.abspath(__file__)] + sys.argv[1:])
    main()
