# Prompt de instalação guiada

Você não precisa saber terminal. Instale só o agente (passo 1) e cole o prompt do passo 2: o próprio agente vira seu guia, confere o que falta e instala o resto com você, um passo de cada vez.

## 1. Instale o agente (uma vez)

| Você assina | Jeito mais fácil |
|---|---|
| **Claude** (Pro ou Max) | Baixe o app **Claude para desktop** em https://claude.ai/download, abra e vá na aba **Code**. Escolha uma pasta qualquer, por exemplo a pasta do seu usuário. |
| **ChatGPT** (Plus, Pro, Business…) | Instale o **Codex** e entre com **Sign in with ChatGPT**. Os comandos estão em [Instalar o agente, seção B](INSTALAR-AGENTE.md#b-codex). |

No Windows, o projeto roda dentro do **Ubuntu (WSL)**. Faça antes o passo 0 do [guia de instalação](INSTALAR-AGENTE.md#0-antes-abrir-o-terminal) e abra o agente dentro do Ubuntu.

O chat comum (claude.ai ou chatgpt.com no navegador) **não** serve: ele não roda comandos no seu computador.

## 2. Cole este prompt no agente

```text
Quero instalar o projeto "Arquiteto de pesquisa" (https://github.com/Oseias623/arquiteto-de-pesquisa) neste computador. Sou iniciante: seja meu guia de instalação, em português, um passo de cada vez.

Como trabalhar comigo:
- Antes de cada comando, diga em uma frase o que ele faz. Espere eu aprovar.
- Se um comando pedir a senha do computador (sudo), avise antes. Eu digito a senha no terminal, nunca no chat.
- Nunca me peça senha, token, código de verificação ou cookie no chat. Logins eu faço na janela do navegador ou no terminal.
- Se algo der erro, leia a mensagem, explique em palavras simples e tente o caminho alternativo do guia do projeto.
- Não poste, não curta, não siga e não comente em nenhum site.

Roteiro:
1. Descubra o sistema (Mac, Linux ou Ubuntu dentro do Windows/WSL) e qual agente eu estou usando (Claude Code ou Codex).
2. Confira o que já está instalado: git, node/npm, python3, ffmpeg, uv, yt-dlp, openpyxl. Mostre uma lista do que tem e do que falta.
3. Clone o projeto em ~/arquiteto-de-pesquisa (se já existir, só rode git pull) e leia docs/INSTALAR-AGENTE.md e o README.md. Siga esses arquivos como fonte oficial dos comandos.
4. Instale o que falta, conforme a seção C do docs/INSTALAR-AGENTE.md para o meu sistema.
5. Configure o navegador da pesquisa (Playwright MCP com perfil em ~/.playwright-pesquisa) do jeito certo para o agente que eu uso, conforme o passo 4 do README. Me diga se preciso fechar e abrir o agente para valer.
6. Pergunte se eu quero subir as planilhas direto no meu Google Drive. Se sim, instale o gcloud e me guie no login (gcloud auth login --enable-gdrive-access --no-launch-browser): eu abro o link, entro na minha conta e colo o código no terminal, não no chat.
7. Pergunte se eu quero a transcrição de fala (whisper.cpp, opcional, demora alguns minutos para compilar). Se sim, siga a seção Transcrição do README.
8. Rode sh scripts/verificar_ambiente.sh dentro da pasta do projeto e resolva cada [falta] que for obrigatório.
9. No fim, me explique em poucas linhas:
   - como abrir o agente na pasta ~/arquiteto-de-pesquisa nas próximas vezes;
   - que na primeira pesquisa uma janela do navegador vai abrir e eu devo entrar no Facebook, Reddit e TikTok com as minhas contas;
   - um exemplo de pedido de pesquisa para eu copiar, com os campos: produto, link oficial, país, idioma, dor/ângulo, modelo de venda e pasta do Drive.
10. Termine com esta mensagem, do jeito que está: "🎉 PARABÉNS! Instalação concluída. Agora vai lá no Instagram do Oséias (https://www.instagram.com/oseiascopy) e conta que conseguiu. Não contou? Paga 10 flexões. 💪"
```

## 3. Depois de instalado

Abra o agente **dentro da pasta `arquiteto-de-pesquisa`** e peça a pesquisa:

> Pesquisa o produto *[nome]* ([link oficial]), país [EUA], idioma [inglês], ângulo [dor], venda por [afiliado], destino: minha pasta do Drive [link].

No app Claude para desktop, isso é escolher a pasta `arquiteto-de-pesquisa` na aba **Code**. No terminal, é `cd ~/arquiteto-de-pesquisa` e depois `claude` ou `codex`.

Tudo fica no seu computador e no seu Drive. Nada é enviado para o autor do projeto.
