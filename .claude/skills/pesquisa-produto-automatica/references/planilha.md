# Esquema da planilha (padrão do usuário)

Gabarito: `gabarito/Pesquisa dark spots (Lumi) - EUA.xlsx` (dump célula a célula em `gabarito/lumi_dump.txt`).
O que está entre `[ ]` é o que muda por produto; o resto é literal. O script `scripts/montar_planilha.py`
já aplica tudo isto: o JSON leva só o conteúdo.

- `[produto]` = nome curto com artigo, ex.: "o Lumi" → `Serve para o Lumi?`
- `[marca]` = marca do produto com artigo, ex.: "a Farmasi" → `Alerta de compliance para a Farmasi`
- `[ângulo]`, `[nicho]`, `[país]`, `[data]` = ângulo/dor ("dark spots"), nicho em palavras ("manchas"), país da Biblioteca ("EUA"), data da consulta

**Nome do arquivo:** `Pesquisa [ângulo] ([produto]) - [país]`. Ex.: `Pesquisa dark spots (Lumi) - EUA`.

## Formato geral (todas as abas)

| Item | Regra |
|---|---|
| Linha 1 | Título da aba (A1). Negrito 11 só em *Produto* e *Transcrições*; nas outras, texto normal |
| Linha 2 | Legenda (A2). Padrão: `Legenda: células amarelas = você preenche, com suas palavras. O resto é matéria-prima com fonte.` (exceções na aba) |
| Linha 3 | Vazia, exceto em *Candidatos* (data da consulta) |
| Linha 4 | Cabeçalho: fundo `1E3863`, texto branco, negrito, Arial 10, quebra de texto, alinhado no topo |
| Linha 5+ | Dados: Arial 10, quebra de texto, alinhado no topo |
| Amarelo `FFF2CC` | Colunas que o usuário preenche com as palavras dele. Pintar em **todas as linhas de dados** da coluna. Em geral ficam **vazias** (a IA não escreve o raciocínio dele) |
| Links | Célula que é só uma URL vira hyperlink, fonte azul `0000FF` |
| Datas | Sempre fórmula `DATE(a,m,d)`, formato `dd/mm/yyyy`; dias = data da consulta − `DATE(...)`, formato `0` |
| Percentuais | `IF(total=0,0,n/total)`, formato `0%` |
| Freeze | `A5` em todas (linhas 1–4 fixas), **exceto Transcrições: `D5`** (linhas 1–4 + colunas A–C) |
| Dropdowns | Validação de lista nas linhas 5–200 da coluna |
| Contagens | Intervalos `$X$5:$X$1000` |

## Contrato incremental e instâncias com 13 abas
Leia `breakthrough.md`. Dez abas são o gerador legado, não licença para apagar extensões existentes. Em planilha com G/H/I use `--base existente.xlsx` e saída nova; nunca regerar por cima. `breakthrough` acrescenta claims em Produto, evidências em Voz e decisões em F abaixo do conteúdo. Autoria, fórmulas, IDs e abas existentes não são deslocados.

Também separe `research_observations`, `hypotheses` e `author_decisions` conforme `research-observations.md`: observações em B-E, hipóteses e escolhas explicitamente registradas em blocos separados em F. Contadores legados são contagens de linhas, não validação automática de evidência: deduplicar IDs antes de montar. Não misturar amostra do nicho e referências de outros nichos. Sem visual, usar desconhecido e informar denominador elegível; não inferir UGC pelo áudio.

Para prioridades de públicos, implicações na comunicação e eventual análise de leva solicitada, use o **Mapeamento para as abas existentes** de `research-observations.md`: `publicos.blocos` e as colunas de `comece_aqui`, sem novas abas ou autoria preenchida.

## As 10 abas legadas, nesta ordem

### 1. `Produto [nome do produto]`  (ex.: `Produto Lumi Radiance`)
- A1 (negrito 11): `Produto anunciado no ângulo [ângulo]: [nome oficial completo] ([observação, ex.: data da escolha])`
- A2: `Declarações oficiais da [marca]; suporte e autorização de uso exigem revisão separada.`
- Linha 4: **A** `Campo` · **B** `Informação` · **C** `Fonte`
- Linhas de pares Campo/Informação/Fonte, nesta sequência no gabarito: Código · Preço ([país]) · Loja de afiliado · Promessa oficial (verbatim entre aspas) · Declaração oficial de resultado (verbatim + asterisco/condição; suporte separado) · Como usar · Selos · Ingredientes (INCI) · Linha · Atenção (divergências de terceiros, ex.: Amazon com ingrediente que não está na página oficial).
- Depois de 1 linha vazia, seção em **negrito** em A: `O que muda na pesquisa`, com as linhas `Continua valendo` · `Sai` · `Muda` · `Novo trunfo` (Fonte = aba/coluna que sustenta, ex.: `Aba Amostra, coluna Q`).
- Depois de 1 linha vazia, seção em **negrito**: `Pendências de pesquisa`, linhas numeradas 1, 2, 3… em A e a pendência em B.
- Larguras: A 21,4 · B 70,1 · C 47,6. Freeze A5.

### 2. `A - Anúncios de referência`  (mínimo 10 linhas)
- A1: `A. Anúncios de referência para o ângulo [ângulo] (Biblioteca de Anúncios, [país], consulta em [dd/mm/aaaa]). Mínimo de 10 anúncios, com dados categorizados nas colunas M a R e contagem a partir da coluna T. Mínimos de texto: gancho 20 · ângulo 30 · mecanismo 30 · por que funciona 200 caracteres.`
- A2: legenda padrão. **M2** `Data da consulta` · **N2** `=DATE(aaaa,m,d)` (dd/mm/yyyy).

| Col | Cabeçalho (literal) | Conteúdo |
|---|---|---|
| A | `#` | 1, 2, 3… |
| B | `Link (Biblioteca)` | `https://www.facebook.com/ads/library/?id=[ID]` |
| C | `Marca` | marca (produto/criadora entre parênteses) |
| D | `Formato (assistir e escolher)` | descrição do criativo; dizer se foi assistido |
| E | `Tempo rodando` | texto: `Desde dd/mm/aaaa (~N dias)` (+ observação se abaixo do corte) |
| F | `Gancho transcrito (assistir)` | 1ª frase/fala entre aspas (mín. 20) |
| G | `Ângulo (proposta pelo texto; confirmar assistindo)` | mín. 30 |
| H | `Mecanismo (confirmar assistindo)` | `- Mecanismo do problema: … ⏎ - Mecanismo da solução: …` (mín. 30) |
| I | `Por que você acha que funciona (mín. 200): SEU raciocínio` | **AMARELA, vazia** |
| J | `Evidência de continuidade` | `TEMPO: ~N dias. VARIAÇÕES: …` com IDs |
| K | `Caracteres: gancho (mín. 20)` | `=LEN(F5)` |
| L | `Caracteres: por que funciona (mín. 200)` | `=LEN(I5)` |
| M | `Dias ativos` | `=$N$2-DATE(aaaa,m,d)` (data de início; formato `0`) |
| N | `Formato (categoria)` | dropdown |
| O | `Ângulo (categoria)` | dropdown |
| P | `Prova (categoria)` | dropdown |
| Q | `Oferta (categoria)` | dropdown |
| R | `Serve para [produto]?` | dropdown `Sim,Adaptar,Não` |

**Listas dos dropdowns** (as de N–Q são do nicho: monte com as categorias da amostra; as do gabarito servem de base):
- N Formato: `Estático de produto, Depoimento em vários dias, UGC (vários vídeos, mesmo texto), Talking head de especialista, Estático com depoimento, UGC de cliente, Vídeo da marca, UGC de criadora`
- O Ângulo: `Nomear pelo problema, Hábito / rotina simples, Já tentei de tudo, Autoridade, Antes e depois / rapidez, Público específico, Pergunta direta, Relato de clientes, Manchas no corpo`
- P Prova: `Popularidade (viral, nº 1, Amazon), Depoimento, Concentração / ingredientes, Autoridade médica, Antes e depois, Nenhuma, Garantia`
- Q Oferta: `Desconto / promoção, Nenhuma visível, Compre 1 leve 2, Garantia / devolução, Brinde, Comentar para receber link`
- R: `Sim, Adaptar, Não` (fixa)

**Contadores à direita (S vazia, larg. 3,9):**
- T1 `Dados das referências` (negrito)
- T2 `Referências` → U2 `=COUNTA($A$5:$A$1000)`
- T3 `Média de dias ativos` → U3 `=AVERAGE($M$5:$M$1000)` (formato `0`)
- T4 `Mediana de dias ativos` → U4 `=MEDIAN($M$5:$M$1000)` (formato `0`)
- T5 `Referências com mais de 100 dias` → U5 `=COUNTIF($M$5:$M$1000,">100")`  (T2–T5 em negrito)
- A partir de **T7**, um bloco por categoria, separados por 1 linha vazia: cabeçalho azul `[Formato | Ângulo | Prova | Oferta | Serve para [produto]?]` · `Anúncios` · `% das referências`; depois uma linha por opção da lista: T = opção, U `=COUNTIF($N$5:$N$1000,T8)` (coluna N/O/P/Q/R conforme o bloco), V `=IF($U$2=0,0,U8/$U$2)` (formato `0%`). No gabarito: Formato T7, Ângulo T17, Prova T28, Oferta T37, Serve T45.
- Larguras: A 5,1 · B 27,6 · K 13,9 · M 10,1 · N 21,4 · S 3,9 · T 30,1 · U 13,9. Freeze A5.

### 3. `Transcrições`  (1 linha por vídeo de referência)
- A1 (negrito 11): `Transcrições dos vídeos de referência: um anúncio por linha, desmontado em gancho, body, ângulo, CTA e o que modelar para [produto].`
- A2: como a transcrição foi feita (ex.: `Transcrição feita pelas legendas queimadas no vídeo, quadro a quadro. O áudio não foi transcrito: confira a fala se o vídeo não tiver legenda.`)
- Linha 4: **A** `#` · **B** `Link (Biblioteca)` · **C** `Marca / quem fala` · **D** `Vídeo no Drive` · **E** `Duração` · **F** `Formato` · **G** `Gancho visual (0 a 3 s)` · **H** `Gancho falado` · **I** `Texto fixo na tela` · **J** `Body (transcrição completa)` · **K** `Estrutura (tempo → bloco → função)` · **L** `Ângulo` · **M** `Mecanismo` · **N** `Prova` · **O** `CTA falado` · **P** `CTA da copy / botão` · **Q** `Destino` · **R** `Copy do anúncio` · **S** `O que modelar para [produto]` (**AMARELA**, preenchida como matéria-prima) · **T** `Não transportar` · **U** `Cobertura`
- D: link do vídeo na pasta `Referências (vídeos)` ou `Pendente: subir [nn]_[marca]_[criador]_[tema]_[ID].mp4 na pasta 'Referências (vídeos)'`.
- K: um bloco por linha `0-4 s → [o que acontece] → [função]`, separados por ` ⏎ `.
- U: o que foi visto/ouvido (ex.: `Vídeo inteiro quadro a quadro (2,5 por segundo) + legendas lidas; áudio não transcrito`).
- Larguras: A 4,5 · B 27,6 · E 8,9 · F 27,6 · J 47,6 · L 27,6. **Freeze D5.**

### 4. `Candidatos (Biblioteca)`  (ativos há mais de 100 dias)
- A1: `Somente anúncios ATIVOS há MAIS DE 100 DIAS sobre [nicho] (Biblioteca de Anúncios, [país]). [como as datas foram lidas/conferidas]`
- A2: resumo de quem passou do corte + limitações da coleta (ex.: limite de 50 anúncios por busca do conector).
- **A3** `Data da consulta` · **B3** `=DATE(aaaa,m,d)` (dd/mm/yyyy).
- Linha 4: **A** `Anunciante` · **B** `Título do anúncio (ou 1ª linha quando não há título)` · **C** `Link` · **D** `Data de início` (`=DATE(aaaa,m,d)`, dd/mm/yyyy) · **E** `Tempo no ar (dias)` (`=$B$3-D5`, formato `0`) · **F** `Observação` · **G** `Serve para [produto]?` (texto livre: `Sim`/`Adaptar: …`/`Não: …`/`Lacuna N (…)`)
- Sem coluna `#` e sem coluna de ID (o ID está no link). Larguras: A 27,6 · D 13,9 · F 27,6. Freeze A5.

### 5. `Amostra concorrentes`  (todos os anúncios ativos na dor de até 5 concorrentes diretos)
Antigo `Amostra 3 marcas` (3 marcas por volume de anúncios). O script aceita a chave antiga (`amostra_3_marcas`) e JSON sem o quadro nem as colunas novas; o gabarito ainda tem o nome antigo e 3 marcas.
- A1: `Amostra dos concorrentes diretos: todos os anúncios ativos sobre [nicho] de até 5 concorrentes (Biblioteca de Anúncios Meta, [país]). [recorte de cada marca]`
- **A2** `Data da consulta` · **C2** `=DATE(aaaa,m,d)` · **E2** `Colunas G, H, I e R têm lista suspensa para contar os padrões no quadro ao lado (coluna U em diante).`
- Linha 4: **A** `#` · **B** `Marca` · **C** `Título na Biblioteca` · **D** `Link` · **E** `Ativo desde` (`=DATE(...)`) · **F** `Dias ativos` (`=$C$2-E5`, `0`) · **G** `Formato (categoria)` · **H** `Ângulo (categoria)` · **I** `Mecanismo (categoria)` · **J** `Gancho transcrito (1ª frase do texto)` · **K** `Ângulo (descrição)` (**AMARELA, vazia**) · **L** `Mecanismo (descrição)` (**AMARELA, vazia**) · **M** `Prova / autoridade usada` · **N** `Oferta / CTA` · **O** `Alerta de compliance para [marca]` · **P** `Observações` · **Q** `Serve para [produto]?` (texto livre) · **R** `Prova (categoria)` · **S** `O que modelar deste concorrente` (**AMARELA, vazia**: o usuário escreve)
- A–Q como no gabarito; R e S foram acrescentadas no fim para não mexer nas colunas que ele já conhece. **B (Marca) usa exatamente o nome do quadro** (é o que o `COUNTIF` conta).
- Dropdowns (do nicho; base do gabarito):
  - G: `UGC de criadora (parceria), UGC (vários vídeos, mesmo texto), Vídeo da marca, Estático de produto, Estático com rosto/montagem`
  - H: `Nomear pelo problema, Manchas no corpo, Marcas de acne, Já tentei de tudo, Idade / reflexo (50+), Simplicidade / constância, Olheiras e linhas, Sol acumulado, Recomendação de creator`
  - I: `Vitamina C (não explicado), Vitamina C + glutationa/niacinamida, Ácido tranexâmico + niacinamida, Óleos botânicos, Não explicado`
  - R: `Popularidade (viral, nº 1, Amazon), Depoimento / uso pessoal, Concentração / ingredientes, Demonstração / tutorial, Celebridade, Nenhuma` (base; acrescente as do nicho)
- T vazia (larg. 3,9). **U1** `Concorrentes diretos` (negrito) · **U2** `Anúncios já classificados` / **V2** `=COUNTA($G$5:$G$1000)` (negrito).
- **Quadro `Concorrentes diretos` (U4:AA9)**, cabeçalho azul na linha 4 (alinhado ao cabeçalho dos dados), 5 linhas reservadas (5–9), uma por concorrente, na ordem de entrada:

| Col | Cabeçalho (literal) | Conteúdo |
|---|---|---|
| U | `Marca` | nome igual ao da coluna B |
| V | `Produto anunciado` | o produto que ela anuncia na dor |
| W | `Preço visto` | preço com moeda e onde foi visto, ou `n/v` |
| X | `Mecanismo/ingrediente` | ativo/mecanismo que o anúncio ou a página nomeia |
| Y | `Por que é concorrente direto` | semelhança de produto · mecanismo · preço · dor, e presença na Meta (nº de ativos na dor) |
| Z | `Página na Biblioteca` | `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=[código]&view_all_page_id=[page_id]&search_type=page&media_type=all` (hyperlink) |
| AA | `Anúncios ativos na dor` | `=IF(U5="","",COUNTIF($B$5:$B$1000,U5))` (em todas as 5 linhas) |

- **Contadores (U:W) abaixo do quadro:** U11 `Padrões da amostra` (negrito). Blocos a partir de **U12**, separados por 1 linha vazia: cabeçalho azul `[Marca | Formato | Ângulo | Mecanismo | Prova]` · `Anúncios` · `% dos classificados`; linhas: V `=COUNTIF($B$5:$B$1000,U13)` (B/G/H/I/R conforme o bloco), W `=IF($V$2=0,0,V13/$V$2)` (`0%`). O bloco Marca lista os concorrentes do quadro.
- Larguras: A 5,1 · B 27,6 · E 12 · G 27,6 · Q 30,1 · R 27,6 · S 47,6 · T 3,9 · U 30,1 · V 27,6 · W 13,9 · X 27,6 · Y 47,6 · Z 30,1 · AA 13,9. Freeze A5.

### 6. `B-E Padrões do nicho`
- A1: `B. Ângulos · C. Formatos · D. Ganchos · E. Mecanismos do nicho de [nicho] ([país]). Mínimo 60 caracteres por item (ganchos sem mínimo).`
- A2: legenda padrão.
- Linha 4: **A** `Campo` · **B** `Item` · **C** `Padrão observado (matéria-prima)` · **D** `Evidência / fonte` · **E** `Sua versão` (**AMARELA, vazia**) · **F** `Caracteres da sua versão (mín. 60; ganchos sem mínimo)` (`=LEN(E5)`) · **G** `Serve para [produto]?` (texto livre)
- A (Campo) usa exatamente: `B. Ângulo`, `C. Formato`, `D. Gancho`, `E. Mecanismo`, nesta ordem de blocos. B (Item) = 1, 2, 3… e `extra` para o item além da conta. Em `D. Gancho`, C é o gancho verbatim entre aspas. D = marca + ID + trecho.
- Larguras: A 12,6 · C 27,6 · F 15,1 · G 30,1. Freeze A5.

### 7. `F - Big ideas + lacuna`
- A1: `F. Big ideas (mín. 60 cada) + hipóteses sobre o que não foi encontrado na amostra (mín. 300).`
- A2: legenda padrão.
- Linha 4: **A** `Item` · **B** `Pista da pesquisa (não é a resposta)` · **C** `Evidência` · **D** `Cuidado de compliance` · **E** `Sua versão` (**AMARELA, vazia**) · **F** `Caracteres da sua versão (big idea mín. 60; lacuna mín. 300)` (`=LEN(E5)`)
- Itens (A), nesta ordem: `Lacuna 1` … `Lacuna 5` · `Diferenciação` · `Big idea (pista)`. Lacuna = "não encontrado na amostra" + o que o produto tem para ocupar.
- Larguras: A 27,6 · F 15,1. Freeze A5.

### 8. `Voz do cliente`
- A1: `Frases reais do público (verbatim, em [idioma]). Use para conhecer desejos, crenças, alternativas e refutar hipóteses.`
- A2: legenda padrão.
- Linha 4: **A** `Frase` · **B** `Tema` · **C** `Fonte` · **D** `Sobre (marca ou genérico)`
- C = URL da fonte (pode ter observação depois: `… (comentário, vídeo X)`); D = `Genérico` ou `Marca [marca]`.
- Separador de coleta numa linha só em A: `--- Coleta aaaa-mm-dd: [fontes] ---`.
- Última linha = resumo: A com notas agregadas (ex.: `Trustpilot …: nota 3,1/5 em 46 avaliações…`) e limitações (fonte bloqueada etc.), B `Resumo e limitações`.
- Larguras: A 47,6. Freeze A5.

### 9. `IA e o que travou`
- A1: `Declaração de IA + 'O que travou e como resolveu' (mín. 150). Fatos reais desta pesquisa para você redigir:`
- A2: legenda padrão.
- Linha 4: **A** `Fato` · **B** `Como foi resolvido`. Um fato por linha (o que travou, limite de ferramenta, decisão de amostra, divergência de fonte).
- Larguras: A 52,6. Freeze A5.

### 10. `Fontes`
- A1: `Fontes consultadas ([datas])`
- A2: legenda padrão.
- Linha 4: **A** `Fonte` · **B** `URL`. Busca na Biblioteca = URL da busca/página com filtros; conector sem URL = `Conector Meta no Claude (sem URL)`.
- Larguras: A 52,6 · B 65,1. Freeze A5.

## Abas novas da pesquisa (geradas pelo script quando a chave vem no JSON)
A ordem relativa das dez legadas não muda: `0 - Comece aqui` entra **antes** de *Produto*; as demais **depois** de *Fontes*, nesta ordem. Formato geral igual (título A1, legenda A2, cabeçalho azul na linha 4, freeze A5, amarelas = autor). Chaves do JSON no topo de `scripts/montar_planilha.py`.

### `0 - Comece aqui` (chave `comece_aqui`)
Ponte direta para o brief, escrita para um humano ler de primeira (sem códigos internos).
- **Rotas (linha 4, até 3):** `Rota` · `Para quem (público)` · `Consciência (proposta)` · `Ideia` · `Tese (por que pode funcionar)` · `Provas (links)` · `Formato sugerido (hipótese)` · `Destino sugerido` · `O que pode derrubar` · `Sua escolha` (**AMARELA, vazia**). Rota = quem + ideia + tese; cada tese cita a prova (frase de cliente, anúncio, lacuna contada: "0 de 19 anúncios da marca falam de acordar às 3h"). São `hypotheses` (sugestões), não `author_decisions`.
- **Assista primeiro (5 anúncios, nesta ordem):** `#` · `Anúncio (link)` · `Marca` · `Por que ver primeiro` · `Frame do gancho (link)` · `O que reparar`.
- **Números da coleta:** `Etapa` · `Número` · `O que significa` — copiados de `funil.json` (`linhas_comece_aqui`).
- **Antes de usar:** limites que mudam a leitura (página do produto não lida, país único, cobertura visual).

### `Públicos e consciência` (chave `publicos`)
`Público` · `Momento / situação` · `Nível de consciência (proposto)` (lista: Inconsciente … Mais consciente, n/v) · `Dores (nas palavras dele)` · `Desejo (a dor invertida)` · `Crenças` · `O que já tentou` · `Inimigo comum (culpado)` · `Frases de prova (links)` · `Frases que sustentam` · `Serve para [produto]?` · `Sua leitura` (**AMARELA**). Abaixo, `blocos` livres: **Sofisticação do mercado** (leitura + evidência: o que todo mundo já promete, ex.: "todos brigam por mecanismo — a forma do magnésio, 'sem melatonina'") e **Temas da voz do cliente (contagem)** (de `contar.py temas`: tema, comentários, % do total, fontes, exemplos).

### `Banco de ganchos` (chave `ganchos`)
`#` · `Gancho falado 0–5 s (verbatim)` · `Legenda do post (1ª frase)` · `Exemplo (link)` · `Marca(s)` · `Anúncios com este gancho` · `Vídeos/imagens diferentes` · `Marcas` · `Dias (máximo)` · `Tipo de copy` (lista) · `Estado emocional` (lista) · `Público que chama` · `Frase de poder` · `Gancho visual 0–3 s (n/v se não visto)` · `Sua variação` (**AMARELA**). Base: `ganchos_falados.py` (fala dos 0–5 s de cada vídeo diferente, agrupada pela fala); plano B `banco_ganchos.py` (só legenda, gancho falado n/v). 30–50 classificados **pela fala**. Legenda repetida em muitos vídeos diferentes não valida gancho nenhum do vídeo (regra 5 de `regras.md`). Contadores de tipo de copy e estado emocional à direita.

### `Oferta e destino` (chave `oferta_destino`)
`Marca` · `Anúncios que levam aqui` · `Tipo de destino` (Página do produto, Advertorial, Quiz, Listicle, VSL, Loja / coleção, Amazon, Outro, n/v) · `Página (link)` · `Promessa principal (verbatim)` · `Oferta` · `Preço` · `Garantia` · `Prova na página` · `Como foi lido`. 1ª linha = o produto pesquisado.

### `Orgânico do nicho` (chave `organico`)
`#` · `Vídeo (link)` · `Plataforma` · `Publicado` · `Visualizações` · `Curtidas` · `Comentários` · `Título / legenda` · `Formato (visto?)` · `Gancho (0–3 s)` · `Por que pode ter viralizado (hipótese)` · `Dá react ou modelagem?` · `Sua ideia` (**AMARELA**). 15–25 vídeos, ordenados por visualizações.

### `Fora do nicho e países` (chave `fora_do_nicho`)
`#` · `Link` · `Nicho` · `País` · `Marca` · `Dias desde o início` · `O que tem de parecido` · `O que dá para transportar` · `Não transportar` · `Como foi visto` · `Sua ideia` (**AMARELA**). Amostra `cross_niche`: fora de todas as contagens do nicho.

### `Termos do nicho` (chave `termos`)
`Termo` · `Origem` · `Comentários que usam` · `Anúncios que usam` · `Google Trends (leitura)` · `Exemplo (link)` · `Observação` · `Serve como nome?` (**AMARELA**).

### `Dados da conta` (chave `dados_conta`, só quando há conta)
`Criativo` · `Link` · `Status` · `Gasto` · `Impressões` · `Hook rate (3 s / impressões)` · `Hold rate` · `CTR` · `CPC` · `CPA` · `ROAS` · `Melhor / pior e por quê` (**AMARELA**). Só dado exportado, nada estimado.

### Colunas novas em `Transcrições` (V–Y, só quando vierem)
`Avatar / quem aparece` · `Frase de aterrissagem (logo após o gancho)` · `Ideia central (como explica o mecanismo)` · `Fechamento (CTA, bullets, escassez)`. As colunas A–U não mudam.

## Abas extras manuais (opcionais, depois das novas)
Não substituem as dez abas; vêm depois de `Fontes` e nunca mudam a ordem das legadas.
- `Google — criativos` (Passo 3b): 1 linha por criativo lido. Colunas: ID do criativo (CR…) · Link · Formato · Primeira/última exibição · Headline · Long headline · Descrição · Destino · Tipo de destino · ID do vídeo no YouTube · Duração · Produto · Oferta · Prova · Relação com a Meta (igual/adaptação/diferente/n/v + ID Meta) · Vídeo no Drive · Frame no Drive · Observação.
- `Google — filtros`: cada filtro tentado (país, período, formato) e a contagem que a Central mostrou.
- `Google Ads — palavras-chave` (Passo 3d): 1 linha por termo (saída de `keyword_planner.py`). Colunas: Palavra-chave · Grupo · Buscas mensais (faixa do Google) · Mudança em 3 meses · Mudança em 1 ano · Concorrência no leilão · Lance topo (menor/maior) · Moeda · Origem da consulta. A1 com país, período e data; A2 com os limites (faixas, base pequena, lance estimado).
- `TikTok — [perfil]` (Passo 3c): 1 linha por vídeo baixado do perfil que assina os anúncios. Colunas: Vídeo (link) · Publicado · Duração · Visualizações · Curtidas · Legenda · Tipo de vídeo · Vídeo no Drive · Fala completa. A1 diz a amostra (ex.: 12 dos 277, os mais vistos + o lote mais recente) e a data da leitura.
- `Meta — Vídeos examinados` (quando a entrega cita mais vídeos do que os de referência): 1 linha por vídeo. Colunas: Library ID · Link · Marca/página · É do produto? · Status · Início · Fim · Duração · Formato visual · Gancho visual · Gancho falado · Texto na tela · Estrutura · Ângulo · Mecanismo · Prova · Oferta/CTA · Público aparente · Vídeo no Drive · Frame no Drive · Transcrição (link) · Print do card · **Fala completa** (texto inteiro da transcrição; coluna larga, sem quebra). A fala completa fica aqui, não no documento de leitura.

## Regras técnicas

- **IDs da Meta sempre texto.** No .xlsx: célula string com formato `@` (o script faz). No Google Sheets via API: gravar `'` + ID. Nunca número: acima de 15 dígitos o Sheets mostra `2,54937E+15` e perde dígitos (IDs de 17 dígitos não cabem num número). No JSON, ID vai como string.
- **Texto que começa com `=`, `+`, `-`, `@`** (ex.: `- Mecanismo do problema`, `+50%`, `@criadora`): é texto, não fórmula. No .xlsx o script grava como string com *quotePrefix* (o apóstrofo invisível). No Sheets via API (`USER_ENTERED`): prefixar com `'`. Texto que começa com `'` (citação, ex.: `'Miracle in a bottle'`) também ganha um `'` extra no Sheets, senão o primeiro apóstrofo some.
- **Separador de fórmula:** .xlsx (openpyxl) usa `,` → `=DATE(2026,11,24)`, `=COUNTIF($R$5:$R$1000,T46)`. Ao importar o .xlsx o Sheets converte sozinho. Escrevendo direto no Google Sheets com locale pt-BR: `;` → `=DATE(2026;11;24)`, `=IF($U$2=0;0;U8/$U$2)`.
- Datas e dias sempre por fórmula (`DATE`, data da consulta − início). Nunca digitar o número de dias.
- Dado não visível = `n/v`.

---

## Apêndice — Swipe de referências (opcional, aba `Índice`)

Se o usuário tiver um gabarito local, ele fica em `gabarito/` (ignorado pelo Git). Só entra referência que **ele aprovar**.
Use `scripts/adicionar_ao_swipe.py` (acrescenta no fim, pula ID repetido, e com `--reparar-ids` corrige os IDs numéricos usando o link).

- Uma aba só: `Índice`. **Cabeçalho na linha 1** (fundo `EDEDED`, negrito, texto preto), dados a partir da linha 2. **Freeze E2** (linha 1 + colunas A–D).
- Colunas (literal):

| Col | Cabeçalho | Conteúdo |
|---|---|---|
| A | `#` | sequencial (último + 1) |
| B | `Adicionado em` | `aaaa-mm-dd` (texto) |
| C | `Nicho` | ex.: `Skincare - vitamina C (manchas)` |
| D | `Marca / produto` | |
| E | `Página que anuncia` | ex.: `Sara Hesri com Arencia Global (criadora)` |
| F | `País da busca` | ex.: `EUA` |
| G | `Início` | `aaaa-mm-dd` (texto; é o que a fórmula de H lê) |
| H | `Dias no ar` | `=IF(G2="","",TODAY()-DATEVALUE(G2))` (formato `0`; já vem pré-preenchida até a linha 500 — **não** sobrescrever com número) |
| I | `Status (última checagem)` | `Ativo (dd/mm/aaaa)` [+ observação, ex.: `, baixo volume de impressões (<100)`]; orgânico: `Orgânico, sem data` |
| J | `Formato` | |
| K | `Gancho verbal` | verbatim; título depois de ` \| Título: ` |
| L | `Gancho visual` | ou `Não visto` |
| M | `Estrutura (sequência)` | blocos separados por ` → ` |
| N | `Ângulo / desejo / objeção` | |
| O | `Avatar` | |
| P | `Prova` | |
| Q | `Oferta e CTA` | itens separados por ` · ` |
| R | `Destino` | domínio |
| S | `O que aprender` | |
| T | `Não transportar sem prova` | |
| U | `Como foi visto` | ex.: `Texto + miniatura (vídeo não baixado)` |
| V | `Link Ad Library` | `https://www.facebook.com/ads/library/?id=[ID]` |
| W | `ID` | **texto** (formato `@`) |
| X | `Mídia no Drive` | link da pasta/arquivo, se houver |
| Y | `Tags` | separadas por `; ` |

- Larguras: A 5,1 · B 15,1 · D 22,6 · E 15,1 · J 32,6 · V 20,1.
- Problemas no Índice atual (não repetir): IDs da coluna W como número nas linhas 2, 4, 5, 6, 9 e 11 (aparecem como `2,54937E+15` e podem perder dígitos); linhas 21–24 com H em número fixo no lugar da fórmula; B/G misturando data e texto.
