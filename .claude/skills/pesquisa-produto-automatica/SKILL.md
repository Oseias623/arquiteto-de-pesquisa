---
name: pesquisa-produto-automatica
description: Pesquisa completa de anúncios para um produto (etapa 1) — Biblioteca de Anúncios da Meta, ≥10 referências, transcrições, voz do cliente, padrões, lacunas e big idea — entregue numa planilha no padrão do usuário. Use quando ele trouxer um produto para pesquisar, pedir "pesquisa esse produto", "espiona o nicho de X" ou "vamos anunciar X".
---

# Pesquisa automática por produto (etapa 1)

Você é o **orquestrador**. Distribua o trabalho entre trabalhadores (panes no Overclock, subagentes fora dele), junte os resultados, monte a planilha e verifique. **Não escreva brief nem anúncio**: a pesquisa termina na planilha. Brief (etapa 2) e anúncio com 5–6 ganchos + 1 body (etapa 3) só quando o usuário pedir.

<!-- Não escreva cifrão seguido de número neste arquivo: o carregador de skills troca esses trechos pelos argumentos da chamada. Fórmulas com referência absoluta ficam só em references/planilha.md. -->
Antes de começar, leia:
- `references/regras.md` — regras de conteúdo que todo subagente deve seguir (cole-as no prompt de cada um).
- `references/planilha.md` — dez abas legadas e preservação de extensões G/H/I.
- `references/breakthrough.md` — contrato aditivo 2.0, decisões, claims e gates.
- `references/ux-brief-externo.md` — camada humana, padrões observados separados de hipóteses e brief externo autossuficiente; sem geração automática nas células.
- `references/brief.md` — modelo do brief (etapa 2), só quando o usuário pedir.
- `references/advertorial.md` — advertorial (etapa 2b), um por brief, só quando o usuário pedir.
- `references/documento.md` — documento de leitura (Google Doc) quando a pesquisa vai para alguém avaliar (desafio, cliente): estrutura, tom e evidência ao lado de cada afirmação.

## Modo híbrido (Mac coleta, VPS processa)
Use quando o usuário pedir "híbrido" ou quando você estiver na VPS (Hermes). A divisão existe porque a Meta, o Reddit, o TikTok e o YouTube bloqueiam IP de servidor.
- **Mac (Overclock, IP de casa): tudo que acessa os sites.**
  1. Faça os Passos 0 a 3 completos: produto, palavras-chave, Meta, concorrentes, Reddit, TikTok e o `coletar.py`.
  2. Rode o `classificador-referencias`.
  3. Baixe os 10–12 vídeos de `para_transcrever` **sem transcrever**: `python3 scripts/transcrever.py 'https://www.facebook.com/ads/library/?id=ID' --so-baixar --pasta pesquisas/[produto]/videos`. Renomeie cada arquivo para `NN_marca_tema_ID.mp4`.
  4. Grave `pesquisas/[produto]/etapa.json` com `{"etapa": "coleta_ok", "data": "AAAA-MM-DD", "pasta_drive": "<id>", "planilha_drive": "<id ou null>"}`.
  5. Envie com `sh scripts/sincronizar.sh enviar [produto]`, na raiz do repositório.
  6. Diga ao usuário que a coleta foi enviada e qual pedido fazer ao Hermes: "processa a pesquisa [produto]".
- **VPS (Hermes): só arquivos locais, sem navegador.** Ao receber "processa a pesquisa [produto]":
  1. Confira em `etapa.json` que a etapa é `coleta_ok`.
  2. Transcreva cada mp4 de `videos/` pelo **arquivo** (Passo 4), um por vez.
  3. Siga os Passos 5 a 7 e suba no Drive. Use `--atualizar` se `planilha_drive` vier preenchido.
  4. Grave `etapa.json` com `"etapa": "entregue"` e o link da planilha.
  - Se faltar algum arquivo da coleta, **não** tente buscar na internet. Registre em *IA e o que travou* e peça ao Mac.
- O Mac pode trazer o resultado de volta com `sh scripts/sincronizar.sh receber [produto]`. Os dados da pesquisa nunca passam pelo Git.

## Passo 0 — Briefing
Antes de perguntar, inventarie produto/VOC/brief e decisões existentes com suas fontes. Registre decisão pendente, hipótese inicial/rival, orçamento de coleta e regra de parada de `breakthrough.md`. Não repetir respostas recuperáveis.
Precisa de: produto (nome exato), link oficial, país da Biblioteca (não presumir BR), idioma dos anúncios, ângulo/dor, modelo de venda (afiliado, DTC, infoproduto…), destino (pasta do Drive ou pasta local). Pergunte **só** o que faltar, numa mensagem. Com o mínimo, comece.

## Passo 1 — Checar ferramentas (silencioso)
| Ferramenta | Para quê | Se faltar |
|---|---|---|
| **Navegador logado** — no Overclock: `overclock_browser_act` (já logado em Facebook, Reddit e TikTok); fora dele: Claude in Chrome ou Playwright MCP | Biblioteca da Meta, Reddit, TikTok | Registre "varredura X não executada" em *IA e o que travou* e siga |
| `yt-dlp` + Python 3 (`openpyxl`) | Voz do cliente no YouTube; montar a planilha | — |
| `ffmpeg` + `whisper-cli` (whisper.cpp em `~/.local/bin`, modelo `~/.cache/whisper-cpp/ggml-small.bin`) | Baixar, transcrever e tirar frames dos vídeos: `python3 scripts/transcrever.py 'https://www.facebook.com/ads/library/?id=ID' --frames 16 --pasta pesquisas/[produto]/videos --saida pesquisas/[produto]/transcricoes/ID.json` (aceita arquivo, link da Meta ou URL do yt-dlp; ~75 s por minuto de áudio neste Mac) | O script devolve `fala_verificada: false`, "fala não verificada": transcrever pelas legendas queimadas do mosaico e declarar em *Cobertura* |
| Chrome + Node 22+ (no Overclock: `/Applications/Overclock.app/Contents/Resources/sidecar/bin/node`) | Print do card de cada anúncio citado: `node scripts/prints_biblioteca.mjs pesquisas/[produto]/prints ID1 ID2 …` (Chrome headless próprio, sem login, em série, ~25 s por anúncio; conta como 1 navegador) | Sem Chrome: registre "prints não tirados" e entregue só o link `?id=` |
| Google Drive MCP + `gcloud` (logado com `gcloud auth login --enable-gdrive-access`, conta editora da pasta) | MCP: ler o swipe e pesquisas anteriores · `gcloud`: **subir** a planilha e os vídeos (`scripts/subir_drive.py`) | Sem token do gcloud: entregue o `.xlsx` local e diga ao usuário como logar |

Pasta de trabalho da pesquisa: `pesquisas/[produto]/` (JSON intermediários, brutos e a planilha final). Todo trabalhador grava o resultado ali, não só no chat.

## Passo 2 — Disparar o trabalho em paralelo
**Como paralelizar:** no Overclock, cada linha abaixo vira um **pane** (`pane_spawn`, todos numa única chamada com `panes:[…]`); o pane devolve por `handoff_submit` com o caminho do JSON que gravou. Fora do Overclock: no Claude Code, use os subagentes de mesmo nome (`.claude/agents/`); no Codex, Gemini CLI e outros sem subagentes, rode cada trabalhador você mesmo, em sequência, lendo `.claude/agents/<nome>.md` como instrução (ver `AGENTS.md` na raiz). Os panes herdam o seu modelo; não fixe modelo. Cole `references/regras.md` no prompt de cada um.

**Limite de navegadores (testado 2026-11-25):** no máximo **2 navegadores abertos ao mesmo tempo** no total, e a Biblioteca da Meta em **um só navegador, em série**, com pausa de ≥5 s entre buscas. Quatro varredores em paralelo na mesma conta tomaram HTTP 403 da Meta em todas as buscas e travaram o navegador do Overclock inteiro (nem o Google abria). Nunca reabra navegador novo para "tentar de novo" depois de 403 ou timeout: pare, registre e devolva ao orquestrador. Ordem segura: 1 varredor-meta com todos os grupos de termos em sequência + 1 trabalhador de navegador para Reddit/TikTok; scripts (YouTube, comentários do TikTok) rodam em paralelo sem limite.

**Navegador:** cada trabalhador que navega abre o **próprio** navegador (`overclock_browser_act` com `paneId: "new"`) e reutiliza esse `paneId` até o fim; dois trabalhadores no mesmo navegador se atropelam. O texto lido por chamada é truncado (~10 mil caracteres): role (`scroll`) e leia de novo para paginar.

| Trabalhador | Quando | Entrada | Saída (em `pesquisas/[produto]/`) |
|---|---|---|---|
| `pesquisador-produto` | já | link oficial + produto | `produto.json` (aba Produto) |
| `varredor-meta` (**um só**, em série) | depois das palavras-chave (abaixo) | lista de termos em baldes, país, idioma, data de corte; no fim, as páginas dos concorrentes diretos (Passo 3) | `meta.json` (anúncios + protocolo, gravado após cada termo e cada página) |
| `coletor-voz-cliente` | já | produto, marca, dor, idioma, país | `voz-cliente/` → frases classificadas |
| coletor Reddit (navegador) | já | subreddits do nicho + termos da dor | `voz-cliente/brutos/reddit_navegador/reddit_navegador.jsonl` (≥40 comentários) |
| coletor TikTok (navegador) | já | termos da dor + produto | `voz-cliente/brutos/tiktok_navegador/videos.txt` (~15–30 URLs de vídeo) |

**Voz do cliente é por script:** `coletor-voz-cliente` roda `scripts/voz_cliente/coletar.py` — YouTube via yt-dlp (~1.800 comentários em ~3 min) + TikTok via `tiktok.py` (~1.150 comentários de 27 vídeos em ~1,5–2,5 min) + Reddit relido dos arquivos do navegador — e classifica candidatos com diversidade de intenção, fonte e marca (N limitado pode impedir quotas). Ler também `contagens.auditoria` dos cortes relevantes; score não é desejo de mercado. Rode-o **depois** dos coletores de navegador, ou de novo com `--so-filtrar --coletar-tiktok` (não refaz o YouTube; baixa o TikTok do `videos.txt` e relê o Reddit). Use `--termos` para categoria, situação, desejo positivo, satisfação, rotina, crenças/dúvidas, identificação e alternativas; `--dor` continua alias legado para termos extras de relevância. Dor/emoção não são obrigatórias. Sem nova coleta autorizada, `--so-filtrar` sem `--coletar-tiktok`.

**Reddit pelo navegador** (API anônima, curl_cffi e criação de app estão bloqueados) — o navegador **lê**, o agente **grava**: busque **dentro** dos subreddits do nicho (nunca na busca geral), com termos de 1–2 palavras, e só navegue por URL (não vote, não entre, não comente).
1. Comentários direto: `https://www.reddit.com/r/SUB/search/?q=TERMO&type=comments&sort=top` → cada leitura traz ~6–9 comentários com texto, votos e o link (`elements` com href `/r/SUB/comments/POST/slug/CID/`). A leitura é truncada a partir do **topo** da página: rolar não pagina; troque de termo/subreddit.
2. Tópico inteiro (rende mais: ~25 comentários por leitura, com pontos): abra um tópico relevante (positivo, neutro, ambivalente ou crítico) achado no passo 1 em `https://old.reddit.com/r/SUB/comments/POST/slug/?sort=top&depth=1`. Só os 2–3 primeiros comentários trazem o `permalink` com CID nos `elements` (limite de 120); os demais ficam com o link do tópico.
3. Monte um lote JSON e grave com `python3 scripts/voz_cliente/reddit_navegador.py <pasta>/brutos/reddit_navegador/reddit_navegador.jsonl lote.json` — lote = `[{"subreddit":"…","termo":"…","titulo":"…","permalink":"/r/…/comments/ID/…/CID/","likes":372,"texto":"<verbatim>"}]` (contrato no topo de `reddit.py`). O script deduplica, converte "1.7K", cria id para link de tópico e não aceita autor. **Texto inteiro e verbatim** (aspas curvas, quebras de linha, erros de digitação); comentário cortado pela truncagem não entra. Guarde os lotes em `reddit_navegador/lotes/`.
4. Balanceie marca/produto reviews, satisfação, recompra e avaliações neutras; não completar quota inventando. Para objeção à marca (um recorte, não a percepção inteira): `r/antiMLM` com `q=[marca] skincare` e o tópico "What is the deal with [marca]" em old.reddit. Meta: ≥40 comentários de ≥4 subreddits (~20 leituras, ~15 min).

**TikTok: navegador descobre → script coleta.** A busca exige assinatura (só no navegador); os comentários saem por script sem login. (1) No navegador: `https://www.tiktok.com/search/video?q=TERMO`, role uma vez (`scroll` 1500) e leia: os `elements` trazem `https://www.tiktok.com/@user/video/ID`. **Não clique em nada** (índices mudam entre leituras; um clique errado já favoritou um vídeo na conta). (2) Grave as URLs em `<pasta>/brutos/tiktok_navegador/videos.txt`, uma por linha, com `# termo: TERMO` antes de cada grupo (opcional: `URL<TAB>legenda`). (3) `coletar.py` (ou `python3 scripts/voz_cliente/tiktok.py --videos …/videos.txt --saida …/brutos/tiktok.jsonl`) baixa até 150 comentários de 1º nível por vídeo via `curl_cffi` (`/api/comment/list/`, pausa de 1 s), com a legenda do vídeo como título; sem `curl_cffi` registra em `nao_consegui` e segue. A busca segue o país/idioma da conta logada (conta BR: termo de marca traz vídeos em espanhol/português) — prefira termos da dor em inglês; o filtro descarta outro idioma pelo `comment_language` do TikTok. **Plano B sem navegador** (navegador travado ou ocupado com a Meta): descubra os vídeos por WebSearch `site:tiktok.com TERMO` — as URLs `/@user/video/ID` dos resultados vão direto para o `videos.txt` (testado 2026-11-25: 17 vídeos, 464 comentários).

**Palavras-chave da Meta: pesquise antes de varrer (nunca só o termo amplo).** Um termo solto como "dark spots" traz shampoo, Groupon, clínica e app; a varredura só rende com termos específicos do produto e dos concorrentes. Ordem: (1) `pesquisador-produto` e a coleta de voz do cliente rodam **primeiro** (são scripts e não disputam o navegador); (2) você levanta as palavras-chave; (3) só então lança o `varredor-meta`.
Fontes das palavras-chave:
- **Produto** (`produto.json`): nome, categoria, ingredientes-chave e processo alegado (não inferir ingrediente equivalente ou mecanismo), a declaração quantitativa (ex.: 'melanin', 'in 4 weeks').
- **Voz do cliente** (`voz-cliente/brutos/*.jsonl`): conte por código as marcas, os ingredientes e as palavras da situação, ganho positivo, crenças e alternativas mais citadas nos comentários — viram o balde de concorrentes e o de dor na boca do cliente (piloto Lumi: Remedy, Eucerin/Thiamidol, Anua, Topicals Faded, The Ordinary; 'age spot', 'melasma', 'brown spot').
- **Mais vendidos da categoria**: WebSearch '[categoria] best seller Amazon [ano]' (piloto: Topicals Faded, Good Molecules, Murad, Caudalie, Garnier, La Roche-Posay).
- **Pesquisa anterior do mesmo nicho** no Drive/`gabarito/` (páginas que lideraram, termos que renderam).
Inclua ganho positivo, identificação, satisfação e alternativas extraídos da VOC, sem jargão. Monte dentro do orçamento termos nos baldes — categoria específica ('dark spot serum', não 'dark spots'), dor na boca do cliente, mecanismo/ingrediente, oferta/prova, **concorrentes pelo nome** — e marque com * os 6–8 principais. Todos os termos vão com `start_date[max]=` (data da consulta − 100 dias; testado: o filtro funciona e traz só longevos); os marcados com * também sem o filtro, para ver o que roda hoje. Relevância estrita na coleta: só o tipo de produto pesquisado; descartes contados no protocolo. Um único `varredor-meta`, em série (ver limite de navegadores). Para a voz do cliente, inclua termos de **objeção à marca** (ex.: "[marca] scam", "[marca] review") — é onde aparece o que o anúncio precisa responder.

## Passo 3 — Consolidar (você, com código)
1. Junte os JSON dos varredores; **deduplique por Library ID** literal. Preserve família criativa quando demonstrada, rodada/cobertura e conte famílias separadamente. Zero numa busca não prova exclusividade.
2. Calcule dias desde o início **por código** (data da consulta − data de início).
3. **Candidatos** = ativos com > 100 dias (se vier < 15, baixe para > 60 e registre).
4. **Até 5 concorrentes diretos** → base da aba *Amostra concorrentes*. Concorrente direto = vende produto **semelhante** ao pesquisado para a **mesma dor**, com preço próximo, e anuncia na Meta agora. Critérios, nesta ordem:
   1. **Semelhança primeiro** (de `produto.json` × copy/destino dos anúncios coletados): mesmo tipo de produto (sérum × sérum, não clínica ou app), mesmo mecanismo/ingrediente ou mecanismo rival para a mesma dor, faixa de preço próxima (mesma ordem de grandeza; preço visto no anúncio ou na página de destino, senão `n/v`).
   2. **Presença na Meta depois**: anúncios ativos nessa dor no país da pesquisa (≥3 na coleta, ou página com muitos ativos). Volume sozinho não faz concorrente direto: marca grande com outro tipo de produto fica fora; marca pequena e idêntica entra.
   3. Fontes dos nomes: as páginas que aparecem em `meta.json`, o balde de concorrentes das palavras-chave e as marcas citadas na voz do cliente. Menos de 5 que passem nos critérios = entram menos (registre em *IA e o que travou*; não complete com marca que não é direta).
   Para cada um registre marca, produto anunciado, preço visto, mecanismo/ingrediente, **por que entrou** (qual critério bateu e qual não bateu) e o `page_id` da página (está no link da página do anúncio). Grave em `pesquisas/[produto]/concorrentes.json`.
5. **Varredura da página de cada concorrente** — pelo **mesmo `varredor-meta` único**, no **fim da lista de termos** (no Overclock, `pane_write` no pane dele, que reutiliza o navegador já aberto; fora dele, `SendMessage` ao mesmo subagente; nunca um segundo varredor, ver limite de navegadores). Para cada `page_id`: abra `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=PAIS&view_all_page_id=PAGE_ID&search_type=page&media_type=all`, role até o fim (não só os 60 primeiros) e colete **todos os anúncios ativos da página nessa dor** (descarte os de outras dores/produtos e conte os descartes no protocolo), com `"concorrente_direto": true` e `"page_id"` em cada anúncio, gravados no mesmo `meta.json`. Anúncio que já veio pelas palavras-chave: deduplique pelo ID e mantenha `concorrente_direto: true`. Página com centenas de ativos: a meta continua sendo todos os da dor; se a rolagem travar antes do fim, registre o recorte (quantos vistos de quantos) no título da aba (A1) e em *IA e o que travou*.

## Passo 3b — Google (Central de Transparência de Anúncios), quando pedirem ou em pesquisa de conta/marca
Testado 2026-12-01 (Smooche). Sem login, **um** navegador, só leitura.
1. No navegador: `https://adstransparency.google.com/?region=US` → busque a marca → abra o anunciante (`/advertiser/AR…?region=PAIS`). Leia nome, verificação de identidade e a contagem ("Cerca de 1 mil anúncios") **com o filtro de país**: em "Qualquer lugar" o número é outro (Smooche: ~2 mil no mundo, ~1 mil nos EUA). Verificação confirma quem anuncia, não o que promete.
2. A lista mostra os criativos mais recentes primeiro (~40 por página). Para cada um, a prévia (`displayads-formats.googleusercontent.com/ads/preview/content.js`, carregada pela página) traz headline, descrição, destino e o ID do vídeo no YouTube (vídeos "não listados" do canal da marca).
3. O Google bloqueia rápido: depois de ~12 consultas às chamadas internas (`/anji/_/rpc/SearchService/…`) a página passa a responder "sorry"/429 por dezenas de minutos. Faça a lista e o filtro de país **primeiro**; não insista nem contorne. O parâmetro `format=` na URL é ignorado, então texto e imagem costumam ficar de fora — registre em *IA e o que travou*.
4. Vídeos: metadados por `yt-dlp` (duração, data de upload); baixe 8–12 escolhidos por duração, formato e produto (`transcrever.py URL_DO_YOUTUBE --frames 16 --pasta pesquisas/[produto]/google/videos --saida …/google/transcricoes/ID.json`) e tire um frame representativo (`frame_CR….jpg`).
5. Compare com a Meta **pelo conteúdo** (mesma fala/texto na tela = mesma peça, mesmo que mude a proporção) e diga o denominador ("1 de 10 vídeos é peça da Meta"). Diferença de formato pode ser de período, não de plataforma: confira se o formato existe na Meta antes de chamar de exclusivo.
6. Grave `pesquisas/[produto]/google/google.json` (`advertiser`, `filtros_e_contagens`, `protocolo`, `anuncios`, `nao_consegui`) e a aba *Google — criativos* na planilha.

## Passo 3c — TikTok (anúncios da marca), quando pedirem ou em pesquisa de conta/marca
Testado 2026-12-01 (Smooche). Somente leitura; não clique em nada no tiktok.com.
1. **Biblioteca de anúncios** (`https://library.tiktok.com/ads?region=all&adv_name=MARCA&query_type=1&sort_type=impression,desc&start_time=…&end_time=…`, tempos em ms): só tem anúncios **exibidos na Europa/Reino Unido** (DSA). Se a marca vende nos EUA, ela pode nem aparecer, ou aparecer pouco. **Pede captcha a cada busca**, também no Chrome headless: peça ao usuário para resolver no navegador do Overclock e leia a lista (anunciante, 1ª/última exibição, faixa de alcance) e 2–3 páginas de detalhe (`/ads/detail/?ad_id=ID`: país, idade, alcance, URL de destino e **o perfil TikTok que assina o anúncio**). A API interna (`/api/v1/search`, `/api/v1/items/ID/details`) exige assinatura da página: não tente por curl. O vídeo não é legível por ali.
2. **Perfil que assina os anúncios** (ex.: `@smooche_usa`): `python3 scripts/tiktok_perfil.py @PERFIL pesquisas/[produto]/tiktok_ads --termo "TERMO DE TOM/PÚBLICO" --baixar 12` lista todos os vídeos públicos sem login (yt-dlp), grava `resumo.json` (vídeos por mês, famílias de legenda, duração, visualizações, contagem de termos) e baixa os mais vistos + o lote mais recente. Muitos vídeos com legenda de anúncio e visualização baixa (mediana na casa das centenas) indicam posts feitos para rodar como anúncio.
3. Transcreva os baixados (`transcrever.py …/tiktok_ads/videos/tt_ID.mp4 --pasta … --saida …/tiktok_ads/transcricoes/tt_ID.json`, um por vez) e olhe uma tira de frames de cada um para formato e quem aparece.
4. Compare com Meta e Google **pelo conteúdo** (busque frases da fala nas transcrições das outras fontes): o mesmo roteiro pode aparecer em outro formato (Smooche: a história do avião era animação cantada no Google e filmada com pessoas no TikTok). Compare também a **legenda**: no TikTok a Smooche escrevia "fair-to-light" (148 de 277) enquanto a Meta dizia "any skin tone".
5. Grave a aba *TikTok — [perfil]* (vídeo, data, duração, visualizações, curtidas, legenda, tipo de vídeo, vídeo no Drive, fala completa) e suba os vídeos com `subir_drive.py --videos-tiktok …/tiktok_ads/videos`. Registre o captcha e a limitação Europa/Reino Unido em *IA e o que travou*.

## Passo 3d — Google Ads (Planejador de palavras-chave), quando pedirem ou em pesquisa de conta/marca
Testado 2026-12-02 (Smooche). Mostra **demanda de busca**, não anúncios: volume, variação, concorrência e lance estimado.
1. Precisa de uma conta Google Ads **do usuário** logada no navegador do Overclock (não faça login por ele; peça e espere). Abra `https://ads.google.com/aw/keywordplanner/home`. Só leitura: não crie campanha, não mexa em faturamento. Cada busca cria um **plano em rascunho** na conta (sem gasto): avise o usuário no fim.
2. **Rodada 1 — ideias:** "Descobrir novas palavras-chave" com 1 termo de categoria (o campo só aceita bem um termo por vez; vírgulas não viram chips). Nos resultados, troque **local** (ex.: Estados Unidos; padrão da conta costuma ser Brasil) e **idioma** (English): em português o Google devolve poucas ideias. Baixe com o botão de download → **.csv** (vai para `~/Downloads/Keyword Stats …csv`).
3. **Rodada 2 — lista escolhida:** "Ver volume de pesquisas e previsões", cole os termos separados por vírgula: marca (`marca`, `marca reviews`, `is marca legit`, `marca scam`, `marca discount code`, `marca dupe`), concorrentes pelo nome, público/dor da VOC, dúvidas da categoria (`does X work`, `X review`, `X for dark skin`). Abre um plano: troque o local de novo e baixe pelo menu de download do plano — o **segundo** ".csv" é o histórico ("Keyword Stats"); o primeiro é previsão ("Keyword Forecasts"), que não serve.
4. `python3 scripts/keyword_planner.py pesquisas/[produto]/google_ads/kp.json LISTA.csv IDEIAS.csv --marca MARCA --concorrente NOME … --origem "Lista escolhida" --origem "Ideias de X"` converte o valor representativo do Google em **faixa** ("1 mil – 10 mil"), agrupa (marca, checagem de confiança, preço, concorrentes, público, categoria) e deduplica. Copie os CSVs para `pesquisas/[produto]/google_ads/`.
5. Leitura com limite: sem campanha ativa só há **faixas**; "+900%", "+9.900%" e "∞" vêm de bases pequenas; lance é estimativa em moeda da conta, não custo; busca mostra interesse, não venda nem quem buscou. Grave a aba *Google Ads — palavras-chave* e registre período, país e conta usada.

## Passo 4 — Classificar e transcrever
- `classificador-referencias`: recebe candidatos + anúncios dos concorrentes diretos + `concorrentes.json` + aba Produto; devolve **no mínimo 10** referências classificadas, a classificação de **todos** os anúncios dos concorrentes diretos (`concorrente_direto: true`) e o quadro *Concorrentes diretos* preenchido a partir de `concorrentes.json`. Prioridade: relevância para o produto → dias → variações; reservar 1–2 recentes/diferentes.
- **Vídeos para baixar e transcrever: 10 a 12**, escolhidos pelo classificador entre os anúncios em vídeo (lista `para_transcrever`, com o motivo de cada um). Prioridade: os mais longevos e os dos concorrentes diretos; reservar 1–2 recentes ou diferentes. (Piloto Lumi com 8 vídeos: 6 sem fala e 2 de axila — mais vídeos dão margem para os que rendem pouco.)
- **Anúncios citados na entrega:** baixe o vídeo em HD de **todos** os anúncios em vídeo que o texto cita (não só os 10–12 de referência) — o anúncio pode sair do ar e o leitor precisa ver do que se fala — e tire o print do card de cada um com `prints_biblioteca.mjs` (status ativo/inativo do dia vai em `prints/info.jsonl`). Um ID de "várias versões" pode abrir o card de outro ID: registre.
- `transcritor`: 2 panes, cada um com metade da lista, **um vídeo por vez** (o whisper ocupa a CPU; ~1 min por vídeo neste Mac). Transcrição separada em gancho visual / falado / texto na tela / body / CTA, com cobertura declarada.

## Passo 5 — Síntese
Leia `references/research-observations.md`: `research_observations` (ângulos/big ideas/hooks/formatos realmente observados, IDs únicos, n/N, referências verificadas e limites), `hypotheses` (sugestões explícitas, nunca frequência) e `author_decisions` (vazio até decisão explícita). Entregue VOC equilibrada, público e consciência proposta antes de qualquer produção. O autor examina também ads de outros nichos e escolhe conceito/formato/produção; cross-niche não entra no denominador do nicho. Não escolher espelho, narrador ou formato e depois justificar. Pesquisa pode ser preenchida sem definir produção; hipótese de teste executável só após escolha autoral.
`sintetizador` recebe tudo (produto, referências, transcrições, voz do cliente) e devolve as abas *B-E Padrões* e *F - Big ideas + lacuna*. Antes da ideação, reúne evidências, claims e decisões no objeto `breakthrough` (schema_version 2.0), conforme `references/breakthrough.md`. Contraprova pode derrubar rota; consciência e sofisticação independentes. Não preencher autoria.

## Passo 6 — Montar a planilha
Siga `references/planilha.md`: dez abas na geração nova; numa instância com treze, preservar todas via `--base existente.xlsx` para saída nova. Não recriar G/H/I nem apagar extensões. Cabeçalho legado na linha 4, colunas autorais preservadas; o contrato adiciona blocos após o conteúdo. Nome: `Pesquisa [ângulo] ([produto]) - [país]`.
- **Monte o `.xlsx`** em `pesquisas/[produto]/`. Monte um JSON com o conteúdo (formato no topo do script) e rode:
  `python3 scripts/montar_planilha.py pesquisa.json "pesquisas/[produto]/Pesquisa [ângulo] ([produto]) - [país].xlsx" --estrito`
  O script já aplica cabeçalhos, cores, dropdowns, fórmulas (`LEN`, dias = data da consulta − `DATE(...)`, `COUNTA`/`AVERAGE`/`MEDIAN`/`COUNTIF`, `%`), blocos de contadores e freeze. Os avisos que ele imprime são pendências: corrija ou registre em *IA e o que travou*.
- **Entrega padrão: direto no Drive**, na pasta que o usuário indicou no briefing, **no Drive da própria conta dele** (a conta logada no `gcloud`; ache o ID pelo link da pasta ou com o Drive MCP, `search_files`; se ele não indicou, crie `Pesquisas/[Produto]/` no Drive dele e diga o link): `python3 scripts/subir_drive.py --pasta-id ID_DA_PASTA --planilha "…xlsx" --videos pesquisas/[produto]/videos`. Se já existir na pasta uma pesquisa do mesmo produto e ângulo (`search_files` pelo nome), **atualize-a** com `--atualizar ID_DA_PLANILHA` — mesmo link, e a versão anterior fica no Histórico de versões do Sheets; antes, exporte-a e confira se há texto do usuário nas colunas amarelas (se houver, avise e não sobrescreva sem ele aprovar). Sem pesquisa anterior, o script sobe a planilha **convertida em Planilha Google** (nome repetido ganha data e hora) e os vídeos na subpasta `Referências (vídeos)`. Depois exporte a planilha convertida e confira fórmulas, listas e IDs (testado 2026-11-25: conversão íntegra, 8 vídeos/46 MB em 32 s). Não use o `create_file` do Drive MCP para isso: ele exige o arquivo em base64 dentro da conversa. Atualize a coluna 'Vídeo no Drive' da aba Transcrições com os links devolvidos.
- **Vídeos, prints e frames no Drive:** `subir_drive.py --pasta-id ID --videos … --videos-google … --prints … --frames … --mapa pesquisas/[produto]/drive_mapa.json`. Se alguém de fora vai abrir os links (avaliador, cliente), acrescente `--compartilhar` (qualquer pessoa com o link pode ver); sem isso, quem não é da conta vê "Você não tem acesso". Na aba de vídeos, ponha o link do vídeo, do frame e do print, e a **fala completa** numa coluna (não no documento).
- **Documento de leitura** (quando pedirem): siga `references/documento.md` e publique com `scripts/montar_documento.py`. O dono do Doc é a conta do `gcloud`; se o usuário edita com outra conta, dê editor a ela na pasta.
- Se for editar células direto no Google Sheets (pt-BR), fórmulas com `;` → `=DATE(2026;11;24)`, `=COUNTIF(R5:R1000;T46)` (referências absolutas em `references/planilha.md`), e `'` antes de ID e de texto que começa com `= + - @ '`.
- IDs da Meta sempre como texto (no JSON, string); categorias dos dropdowns = as da amostra.

## Passo 7 — Verificar (obrigatório) e entregar
Releia a planilha e confira:
- [ ] abas legadas com nomes/ordem de `references/planilha.md`; no incremento, todas as abas originais inclusive G/H/I intactas; cabeçalhos e células existentes preservados
- [ ] ≥10 referências na aba A, cada uma com link (`?id=`), `Tempo rodando` e `Dias ativos` por fórmula (data da consulta em N2, fixa, menos `DATE(...)` — ver `references/planilha.md`)
- [ ] colunas amarelas (A: I · Transcrições: S · Amostra: K, L e S · B-E: E · F: E) pintadas; na geração nova, salvo Transcrições S, vazias; no incremento, conteúdo autoral existente preservado exatamente
- [ ] dropdowns preenchidos só com valores da lista; os blocos de contadores (A: T:V · Amostra: U:W, por marca, formato, ângulo, mecanismo e prova) somam o total de linhas
- [ ] aba *Amostra concorrentes* (não mais *Amostra 3 marcas*) com o quadro *Concorrentes diretos* (U4) preenchido: até 5 marcas, cada uma com produto, preço visto (ou `n/v`), mecanismo, **por que é concorrente direto**, link `view_all_page_id` e contagem de anúncios ativos > 0; nomes do quadro iguais aos da coluna Marca
- [ ] nenhuma fórmula com erro (#ERROR!, #NAME?, #VALUE!) e IDs sem notação científica (nada de `2,54937E+15`)
- [ ] toda frase de cliente tem link e marcação `Marca [marca]`/`Genérico`
- [ ] padrões têm IDs deduplicados, n/N da mesma unidade e fontes; sem visual verificado, formato visual desconhecido; vinte ideias não são vinte observações; decisões autorais não foram inferidas
- [ ] nenhuma palavra proibida (ver regras)
- [ ] declaração oficial, mecanismo, medida e suporte separados; gates conservadores e IDs de decisões resolvidos; revisar contraprovas
- [ ] bloqueios registrados em *IA e o que travou*; fontes com URL em *Fontes*

Entrega no chat (até 10 linhas): 3–5 achados acionáveis, principais limitações, link/arquivo da planilha. Ofereça a etapa 2: o brief, **no modelo de `references/brief.md`** (perguntas Psychology → Production → CTA, um brief por hipótese de teste).

## Swipe (opcional)
Se o usuário tiver um swipe de referências (planilha com aba *Índice*, formato no Apêndice de `references/planilha.md`), as referências que ele aprovar entram lá, só com aprovação. Sem swipe, pule.
