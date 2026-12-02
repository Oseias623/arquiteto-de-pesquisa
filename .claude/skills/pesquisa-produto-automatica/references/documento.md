# Documento de leitura (Google Doc) — quando a pesquisa vai para alguém avaliar

Use quando o usuário pedir um **documento** além da planilha: pesquisa de conta/marca para um desafio, um cliente ou um gestor. A planilha continua sendo o inventário; o Doc é o que a pessoa **lê**. Aprendido na pesquisa Smooche (desafio DTC, 2026-12-01).

## Quem lê e o que precisa achar
Escreva pensando em quem vai **avaliar** o usuário: precisa ver rápido o que foi coletado, o que ele concluiu e **por que**. O documento é do usuário, em primeira pessoa ("comecei pela Biblioteca…", "o que concluo"). Se o pedido trouxer uma lista de perguntas (ex.: o briefing do desafio), **as seções seguem essa lista, na mesma ordem**; extras vêm depois.

Estrutura que funcionou (lista do desafio DTC; numere na ordem em que as seções aparecerem):
1. **O que descobri** — abre o documento. Raciocínio em ordem, 5–7 parágrafos curtos: por onde comecei, o que chamou atenção, o que fui conferir depois, a conclusão de cada etapa. Nada de "leitura em uma página" ou resumo executivo genérico.
2. O que parece estar funcionando (cada item com "Por que acho isso:" e os anúncios)
3. O que parece não estar funcionando / menos interessante
4. Públicos que aparecem com frequência
5. Ângulos, conceitos, formatos e mensagens que se repetem
6. Anúncios com os sinais públicos mais fortes (tabela: Anúncio · O que é · Sinal público · Evidência)
7. Padrões entre anúncios
8. Consumidores (confirma × contradiz × reclamação com a marca, verbatim com link)
9. Concorrentes (tabela + o que a comparação mostrou)
10. Google (se houve coleta): um parágrafo do que foi visto + **tabela dos vídeos baixados** (Criativo · Tipo de vídeo · Para quem fala · Duração · Vídeo) + "o que muda em relação à Meta" + Meta × Google lado a lado + o que concluo
10b. Demanda de busca no Google Ads (se houve coleta), dentro da seção do Google: tabela curta com 10–15 termos que sustentam a leitura (marca, checagem de confiança, público, concorrentes), 4–5 bullets do que isso mostra e uma linha de limites; os demais termos ficam na aba da planilha
11. TikTok (se houve coleta): onde achei os anúncios (biblioteca só Europa/Reino Unido + perfil que assina), o que há no perfil (volume, legendas, lotes), os tipos de vídeo com link do post e do vídeo no Drive, o que muda em relação à Meta e o que concluo
12. Insights, e por que cheguei a cada um
13. Como pesquisei e os limites — **no fim**, curto (tabela de fontes + 5–6 limites)
14. A planilha de evidências — um parágrafo com o link e uma linha por aba **visível** (o usuário pode ocultar abas que não quer mostrar; confira `hidden` na API antes de citar)
15. Fontes e anexos

## Tom (o que o usuário corrigiu)
- **Sem aviso de IA** ("Sobre este documento… feito com apoio de IA") e sem rótulos "Interpretação"/"Observado". Separe fato de conclusão com "Por que acho isso:" e "O que concluo:" — continua cumprindo `research-observations.md`, sem cara de relatório de máquina.
- **Sem bastidor técnico** no texto: nada de "mosaicos de 1 frame por segundo", "Whisper", "examinei os 16 s iniciais", "RPC", "erro 429". Diga o que foi lido/assistido e os limites em linguagem simples ("o Google bloqueou as consultas depois disso").
- Seções do Google e de limites **diretas**: um extrato do que achei e as considerações (que tipo de vídeo, para qual público), não um protocolo.
- Frases curtas; um parágrafo por ideia; números sempre com o denominador (125 de 190).
- Regras de `regras.md` continuam valendo (palavras proibidas, sinais não são resultado, amostra ≠ conta inteira).

## Evidência ao lado de cada afirmação
- Todo anúncio citado sai como `{ad:ID}`: ID com link da Biblioteca + "(vídeo · print)" do Drive. Na tabela de sinais, `{ev:ID}`: "frame · vídeo · print". Criativos do Google: `{gid:CR…}` e `{gv:CR…}`.
- Por quê: o anúncio pode sair do ar, e o avaliador precisa ver do que estamos falando sem procurar.
- Transcrição completa **não vai no Doc** (deixa cansativo): vai na planilha, aba de vídeos, coluna "Fala completa", e no Drive. No Doc, só a frase que sustenta a conclusão.

## Anexos
- **A — Vídeos da Meta**: uma imagem (frame) de cada vídeo citado, com link do anúncio e do vídeo (`{anexo-frames}`).
- **B — Vídeos do Google**: idem (`{anexo-frames-google}`).
- **C — Prints dos cards**: na ordem em que os anúncios aparecem no texto, com status do dia (`{anexo-prints}`).

## Como gerar
1. Baixe em HD **todos os vídeos citados** (`transcrever.py URL --so-baixar`), tire 1 frame representativo de cada (`frame_ID.jpg`; confira que a imagem representa o vídeo) e os prints (`prints_biblioteca.mjs`).
2. `subir_drive.py --pasta-id … --videos … --videos-google … --prints … --frames … --compartilhar --mapa drive_mapa.json`. **`--compartilhar` é obrigatório** quando quem lê não tem acesso ao Drive do usuário; sem ele os links abrem "Você não tem acesso".
3. Escreva `documento.md` com os marcadores e rode `montar_documento.py documento.md --mapa drive_mapa.json --frames … --frames-google … --prints-info prints/info.jsonl --anunciante-google AR… --pasta-id … --titulo "…"` (depois, `--doc-id` para atualizar o mesmo link).
4. O HTML já sai com 9 pt entre parágrafos (texto colado sem espaço cansa a leitura) e o Doc fica editável. Confira se o usuário edita com a conta dele: o dono é a conta do `gcloud`; se ele usa outra conta do Google, dê **editor** a ela na pasta (pergunte o e-mail).
5. Antes de substituir um Doc existente, exporte a versão atual (backup) e confira se o usuário editou algo à mão — se editou, aplique as mudanças por cima, não sobrescreva.

## Depois que o usuário editar
O Doc é dele: depois da primeira entrega, **não republique o HTML inteiro** (apaga o que ele mudou). Para acrescentar algo, insira só o trecho novo pela API do Docs (`batchUpdate` com `insertText` no índice do parágrafo âncora, depois `updateTextStyle` para negrito/links e `createParagraphBullets`), renumere títulos com `replaceAllText` e exporte um backup antes.
