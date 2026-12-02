#!/usr/bin/env python3
"""Sobe a planilha da pesquisa e os vídeos de referência para a pasta do produto no Google Drive.

Uso:
  python3 subir_drive.py --pasta-id ID_DA_PASTA_DO_PRODUTO --planilha "Pesquisa ....xlsx" [--videos pasta/videos]
      [--videos-google DIR] [--prints DIR] [--frames DIR] [--compartilhar] [--mapa drive_mapa.json] [--sem-converter]

- Autenticação: token do gcloud (`gcloud auth login --enable-gdrive-access`, uma vez, com a conta que é editora da pasta).
- A planilha sobe convertida em Planilha Google (use --sem-converter para manter .xlsx).
  --atualizar ID_DA_PLANILHA: substitui o conteúdo de uma Planilha Google existente (mesmo link; a versão
  anterior fica no Histórico de versões do Sheets). Use quando já houver pesquisa do mesmo produto e ângulo.
  Sem --atualizar, se já existir uma com o mesmo nome na pasta, cria outra com sufixo de data e hora.
- Vídeos (*.mp4) vão para a subpasta "Referências (vídeos)" (criada se faltar); os que já existirem com o mesmo nome são pulados.
  --videos-google DIR / --videos-tiktok DIR: idem, nas subpastas "Vídeos do Google" / "Vídeos do TikTok".
- --prints DIR: prints dos cards da Biblioteca (*.png, de prints_biblioteca.mjs) na subpasta "Prints da Biblioteca".
- --frames DIR: um frame por vídeo (*.jpg) na subpasta "Frames dos vídeos".
- --compartilhar: qualquer pessoa com o link pode VER a pasta (e tudo dentro dela). Use quando o documento for lido
  por quem não tem acesso ao seu Drive (avaliador, cliente); sem isso os links dão "Você não tem acesso".
- --mapa ARQ.json: grava/atualiza {nome_do_arquivo: link} de tudo que está nas subpastas (entrada do montar_documento.py).
- Saída: JSON com o link de cada arquivo enviado e o que foi pulado ou falhou.
"""
import argparse
import datetime
import glob
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/drive/v3/files"
UPLOAD = "https://www.googleapis.com/upload/drive/v3/files"
SUBPASTA_VIDEOS = "Referências (vídeos)"
SUBPASTAS = {"videos": (SUBPASTA_VIDEOS, "*.mp4", "video/mp4"),
             "videos_google": ("Vídeos do Google", "*.mp4", "video/mp4"),
             "videos_tiktok": ("Vídeos do TikTok", "*.mp4", "video/mp4"),
             "prints": ("Prints da Biblioteca", "*.png", "image/png"),
             "frames": ("Frames dos vídeos", "*.jpg", "image/jpeg")}
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
SHEET = "application/vnd.google-apps.spreadsheet"
FOLDER = "application/vnd.google-apps.folder"


def token():
    try:
        return subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("sem token: rode `gcloud auth login --enable-gdrive-access` com a conta editora da pasta")


def chamar(tok, metodo, url, corpo=None, tipo="application/json"):
    req = urllib.request.Request(url, data=corpo, method=metodo,
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": tipo})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode() or "{}")


def listar(tok, pai, nome=None, mime=None):
    q = ["'%s' in parents" % pai, "trashed = false"]
    if nome:
        q.append("name = '%s'" % nome.replace("\\", "\\\\").replace("'", "\\'"))
    if mime:
        q.append("mimeType = '%s'" % mime)
    url = API + "?" + urllib.parse.urlencode({"q": " and ".join(q), "fields": "files(id,name,webViewLink)",
                                              "supportsAllDrives": "true", "includeItemsFromAllDrives": "true"})
    return chamar(tok, "GET", url).get("files", [])


def subir(tok, caminho, pai, nome, mime_origem, mime_destino=None):
    meta = {"name": nome, "parents": [pai]}
    if mime_destino:
        meta["mimeType"] = mime_destino
    limite = "subir-drive-limite"
    with open(caminho, "rb") as f:
        dados = f.read()
    corpo = (("--%s\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n" % limite).encode()
             + json.dumps(meta).encode()
             + ("\r\n--%s\r\nContent-Type: %s\r\n\r\n" % (limite, mime_origem)).encode()
             + dados + ("\r\n--%s--" % limite).encode())
    url = UPLOAD + "?uploadType=multipart&supportsAllDrives=true&fields=id,name,webViewLink"
    return chamar(tok, "POST", url, corpo, "multipart/related; boundary=" + limite)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta-id", required=True)
    ap.add_argument("--planilha")
    ap.add_argument("--videos")
    ap.add_argument("--videos-google")
    ap.add_argument("--videos-tiktok")
    ap.add_argument("--prints")
    ap.add_argument("--frames")
    ap.add_argument("--compartilhar", action="store_true")
    ap.add_argument("--mapa")
    ap.add_argument("--sem-converter", action="store_true")
    ap.add_argument("--atualizar", metavar="ID_DA_PLANILHA")
    a = ap.parse_args()
    tok = token()
    rel = {"planilha": None, "videos": [], "pulados": [], "falhas": []}

    if a.planilha and a.atualizar:
        with open(a.planilha, "rb") as f:
            dados = f.read()
        url = UPLOAD + "/" + a.atualizar + "?uploadType=media&supportsAllDrives=true&fields=id,name,webViewLink,modifiedTime"
        try:
            rel["planilha"] = chamar(tok, "PATCH", url, dados, XLSX)
        except urllib.error.HTTPError as e:
            rel["falhas"].append({"arquivo": a.planilha, "erro": "%s %s" % (e.code, e.read().decode()[:300])})
    elif a.planilha:
        nome = os.path.splitext(os.path.basename(a.planilha))[0]
        if a.sem_converter:
            nome += ".xlsx"
        if listar(tok, a.pasta_id, nome):
            nome += " (" + datetime.datetime.now().strftime("%Y-%m-%d %H%M") + ")"
        try:
            rel["planilha"] = subir(tok, a.planilha, a.pasta_id, nome, XLSX, None if a.sem_converter else SHEET)
        except urllib.error.HTTPError as e:
            rel["falhas"].append({"arquivo": a.planilha, "erro": "%s %s" % (e.code, e.read().decode()[:300])})

    mapa = {}
    for chave, (nome_sub, padrao, mime) in SUBPASTAS.items():
        pasta = getattr(a, chave)
        if not pasta:
            continue
        achadas = listar(tok, a.pasta_id, nome_sub, FOLDER)
        if achadas:
            sub = achadas[0]["id"]
        else:
            sub = chamar(tok, "POST", API + "?supportsAllDrives=true&fields=id",
                         json.dumps({"name": nome_sub, "mimeType": FOLDER, "parents": [a.pasta_id]}).encode())["id"]
        existentes = {f["name"]: f for f in listar(tok, sub)}
        rel.setdefault(chave, [])
        for v in sorted(glob.glob(os.path.join(pasta, padrao))):
            nome = os.path.basename(v)
            if nome in existentes:
                rel["pulados"].append(nome)
                continue
            try:
                f = subir(tok, v, sub, nome, mime)
                rel[chave].append(f)
                existentes[nome] = f
            except urllib.error.HTTPError as e:
                rel["falhas"].append({"arquivo": nome, "erro": "%s %s" % (e.code, e.read().decode()[:300])})
        mapa[chave] = {"pasta": "https://drive.google.com/drive/folders/" + sub,
                       "arquivos": {n: f["webViewLink"] for n, f in existentes.items()}}

    if a.compartilhar:
        chamar(tok, "POST", API + "/" + a.pasta_id + "/permissions?supportsAllDrives=true",
               json.dumps({"type": "anyone", "role": "reader"}).encode())
        rel["compartilhada"] = "qualquer pessoa com o link pode ver"

    if a.mapa:
        antigo = json.load(open(a.mapa)) if os.path.exists(a.mapa) else {}
        antigo.update(mapa)
        with open(a.mapa, "w") as f:
            json.dump(antigo, f, ensure_ascii=False, indent=1)

    print(json.dumps(rel, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
