#!/usr/bin/env python3
"""Monta o documento de leitura da pesquisa (Markdown com marcadores) e publica como Google Doc.

Uso:
  python3 montar_documento.py documento.md --mapa drive_mapa.json [--frames DIR] [--frames-google DIR]
      [--anunciante-google AR...] (--doc-id ID_DO_DOC | --pasta-id ID_DA_PASTA --titulo "Nome") [--so-html saida.html]

Marcadores no Markdown (cada um vira links clicáveis para o Drive; o mapa vem de subir_drive.py --mapa):
  {ad:ID}      → ID com link da Biblioteca + "(vídeo · print)" quando existirem no Drive
  {ev:ID}      → "frame · vídeo · print" (coluna Evidência de tabela)
  {gid:CR...}  → código do criativo com link da Central de Transparência do Google (precisa --anunciante-google)
  {gv:CR...}   → "vídeo" com o link do vídeo do Google salvo no Drive
  {anexo-frames}         → uma imagem de cada vídeo da Meta (arquivos frame_ID.jpg de --frames), com link do anúncio e do vídeo
  {anexo-frames-google}  → idem para o Google (CR....jpg de --frames-google)
  {anexo-prints}         → lista dos prints na ordem em que os anúncios aparecem no texto (status lido de prints/info.jsonl se houver)
Markdown aceito: # títulos, parágrafos, listas (- e 1., um nível de sub-lista com 2 espaços), tabelas |, ---, **negrito**, *itálico*, [texto](url).

Saída: HTML com espaço entre parágrafos (9 pt) e tabelas com borda; o Google Docs importa e o documento fica editável.
--doc-id substitui o conteúdo de um Doc existente (mesmo link; versão anterior no Histórico de versões).
"""
import argparse
import base64
import html
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subir_drive as sd  # noqa: E402

LIB = "https://www.facebook.com/ads/library/?id="
P = "margin:0 0 9pt 0;line-height:1.3"
CSS = ("body{font-family:Arial;font-size:11pt}table{border-collapse:collapse}"
       "td,th{border:1px solid #999;padding:5px;font-size:9pt;vertical-align:top}th{background:#f1f1f1}h2{margin-top:18pt}")


def link(t, u):
    return "[%s](%s)" % (t, u)


class Mapa:
    def __init__(self, caminho):
        m = json.load(open(caminho)) if caminho else {}
        self.arq = {k: v.get("arquivos", {}) for k, v in m.items()}

    def achar(self, grupo, id_, ext):
        for nome, url in self.arq.get(grupo, {}).items():
            if nome.endswith(ext) and re.search(r"(^|[^0-9A-Z])%s([^0-9]|$)" % re.escape(id_), nome):
                return url
        return None

    def video(self, i): return self.achar("videos", i, ".mp4")
    def print_(self, i): return self.achar("prints", i, ".png")
    def frame(self, i): return self.achar("frames", i, ".jpg")
    def gvideo(self, c): return self.achar("videos_google", c, ".mp4")


def expandir(md, mp, ar):
    def ad(m):
        i = m[1]
        x = [link("vídeo", mp.video(i))] if mp.video(i) else []
        if mp.print_(i):
            x.append(link("print", mp.print_(i)))
        return link(i, LIB + i) + (" (" + " · ".join(x) + ")" if x else "")

    def ev(m):
        i = m[1]
        x = [(t, u) for t, u in (("frame", mp.frame(i)), ("vídeo", mp.video(i)), ("print", mp.print_(i))) if u]
        return " · ".join(link(t, u) for t, u in x) or "n/v"

    def gid(m):
        if not ar:
            sys.exit("{gid:...} precisa de --anunciante-google")
        return link(m[1], "https://adstransparency.google.com/advertiser/%s/creative/%s?region=US" % (ar, m[1]))

    def gv(m):
        u = mp.gvideo(m[1])
        return link("vídeo", u) if u else "n/v"

    md = re.sub(r"\{ad:(\d+)\}", ad, md)
    md = re.sub(r"\{ev:(\d+)\}", ev, md)
    md = re.sub(r"\{gid:(CR\d+)\}", gid, md)
    return re.sub(r"\{gv:(CR\d+)\}", gv, md)


def inl(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: '<a href="%s">%s</a>' % (m[2].replace("&amp;", "&").replace("&", "&amp;"), m[1]), s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"(?<![\w*])\*(?!\s)(.+?)\*(?!\w)", r"<em>\1</em>", s)


def converter(texto):
    out, linhas, k = [], texto.split("\n"), 0
    while k < len(linhas):
        l = linhas[k]
        if not l.strip():
            k += 1
            continue
        if l.startswith("<!--RAW"):
            out.append(l[7:-3])
            k += 1
            continue
        if l.startswith("#"):
            n = len(l) - len(l.lstrip("#"))
            out.append("<h%d>%s</h%d>" % (n, inl(l[n:].strip()), n))
            k += 1
            continue
        if l.strip() == "---":
            out.append("<hr />")
            k += 1
            continue
        if l.startswith("|"):
            rows = []
            while k < len(linhas) and linhas[k].startswith("|"):
                rows.append(linhas[k])
                k += 1
            cel = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]  # noqa: E731
            t = "<table><tr>" + "".join("<th>%s</th>" % inl(c) for c in cel(rows[0])) + "</tr>"
            for r in rows[2:]:
                t += "<tr>" + "".join("<td>%s</td>" % inl(c) for c in cel(r)) + "</tr>"
            out.append(t + '</table><p style="margin:0"></p>')
            continue
        m = re.match(r"(\s*)(- |\d+\. )", l)
        if m:
            tag = "ol" if m[2][0].isdigit() else "ul"
            h, aberto, primeiro = "<%s>" % tag, False, True
            while k < len(linhas) and re.match(r"\s*(- |\d+\. )", linhas[k]):
                ind = len(linhas[k]) - len(linhas[k].lstrip())
                txt = re.sub(r"^\s*(- |\d+\. )", "", linhas[k])
                k += 1
                if ind == 0:
                    if aberto:
                        h += "</ul>"
                        aberto = False
                    h += ("" if primeiro else "</li>") + '<li style="%s">%s' % (P, inl(txt))
                    primeiro = False
                else:
                    if not aberto:
                        h += "<ul>"
                        aberto = True
                    h += '<li style="%s">%s</li>' % (P, inl(txt))
            out.append(h + ("</ul>" if aberto else "") + "</li></%s>" % tag)
            continue
        par = [l]
        k += 1
        while k < len(linhas) and linhas[k].strip() and not re.match(r"(#|\||---|<!--RAW|\s*(- |\d+\. ))", linhas[k]):
            par.append(linhas[k])
            k += 1
        out.append('<p style="%s">%s</p>' % (P, inl(" ".join(par))))
    return "\n".join(out)


def img(caminho):
    return '<!--RAW<p><img src="data:image/jpeg;base64,%s" width="260"></p>-->' % base64.b64encode(open(caminho, "rb").read()).decode()


def anexo_frames(pasta, mp, google, ar):
    if not pasta or not os.path.isdir(pasta):
        return "*(sem frames)*"
    out, nomes = [], sorted(os.listdir(pasta))
    if any(n.startswith("frame_") for n in nomes):  # com frames escolhidos, ignora miniaturas soltas
        nomes = [n for n in nomes if n.startswith("frame_")]
    for f in nomes:
        m = re.fullmatch(r"(?:frame_)?(CR\d+|\d+)\.jpg", f)
        if not m:
            continue
        i = m[1]
        if google:
            ini = link(i, "https://adstransparency.google.com/advertiser/%s/creative/%s?region=US" % (ar, i)) if ar else i
            v = mp.gvideo(i)
        else:
            ini, v = link(i, LIB + i), mp.video(i)
        out += ["**%s**%s" % (ini, " · " + link("vídeo", v) if v else ""), img(os.path.join(pasta, f)), ""]
    return "\n".join(out)


def anexo_prints(md, mp, info):
    st = {}
    if info and os.path.exists(info):
        for l in open(info):
            d = json.loads(l)
            st[d["id"]] = "%s em %s" % (d.get("status", "n/v"), "/".join(reversed(d.get("data", "").split("-")[1:])))
    ordem = []
    for m in re.finditer(r"\{(?:ad|ev):(\d+)\}|ads/library/\?id=(\d+)", md):
        i = m[1] or m[2]
        if i not in ordem:
            ordem.append(i)
    out = []
    for i in ordem:
        if mp.print_(i):
            x = [link("print", mp.print_(i))] + ([link("vídeo", mp.video(i))] if mp.video(i) else [])
            out += ["**%s**%s · %s" % (link(i, LIB + i), " · " + st[i] if i in st else "", " · ".join(x)), ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--mapa")
    ap.add_argument("--frames")
    ap.add_argument("--frames-google")
    ap.add_argument("--prints-info", help="info.jsonl do prints_biblioteca.mjs (status de cada card)")
    ap.add_argument("--anunciante-google")
    ap.add_argument("--doc-id")
    ap.add_argument("--pasta-id")
    ap.add_argument("--titulo")
    ap.add_argument("--so-html")
    a = ap.parse_args()
    mp = Mapa(a.mapa)
    md = open(a.md).read()
    md = md.replace("{anexo-prints}", anexo_prints(md, mp, a.prints_info))
    md = md.replace("{anexo-frames}", anexo_frames(a.frames, mp, False, a.anunciante_google))
    md = md.replace("{anexo-frames-google}", anexo_frames(a.frames_google, mp, True, a.anunciante_google))
    md = expandir(md, mp, a.anunciante_google)
    sobra = re.findall(r"\{(?:ad|ev|gid|gv|anexo-[a-z-]+)[^}]*\}", md)
    if sobra:
        sys.exit("marcadores não resolvidos: %s" % sobra[:5])
    doc = '<html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (CSS, converter(md))
    if a.so_html:
        open(a.so_html, "w").write(doc)
        print(a.so_html, len(doc))
        return
    tok = sd.token()
    if a.doc_id:
        url = sd.UPLOAD + "/" + a.doc_id + "?uploadType=media&supportsAllDrives=true&fields=id,name,webViewLink"
        r = sd.chamar(tok, "PATCH", url, doc.encode(), "text/html")
    elif a.pasta_id and a.titulo:
        caminho = a.md + ".html"
        open(caminho, "w").write(doc)
        r = sd.subir(tok, caminho, a.pasta_id, a.titulo, "text/html", "application/vnd.google-apps.document")
    else:
        sys.exit("use --doc-id, ou --pasta-id com --titulo, ou --so-html")
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
