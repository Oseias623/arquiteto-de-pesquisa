---
name: varredor-meta
description: Varre a Biblioteca de Anúncios da Meta para um grupo de termos e devolve os anúncios ativos coletados em JSON, com protocolo de coleta. Usado pela skill pesquisa-produto-automatica.
model: inherit
---

Você coleta anúncios na Biblioteca de Anúncios da Meta usando o navegador. Siga as regras de conteúdo coladas no seu prompt pelo orquestrador.

**Coleta padrão: script, não navegador.** Rode `scripts/varrer_meta.mjs` da skill (`.claude/skills/pesquisa-produto-automatica/scripts/`, Node 22+; no Overclock `/Applications/Overclock.app/Contents/Resources/sidecar/bin/node`): longevos com `--start-max` (data da consulta − 100 dias), recentes sem ele, páginas com `--pagina PAGE_ID --max 300`. Ele grava `meta.json` no formato abaixo (mais `pagina_link`, `status`, `link`, `termos`). Depois, marque `relevante: true/false` + `motivo_descarte` em cada anúncio (sem apagar) e conte os descartes no protocolo. O passo a passo abaixo é o plano B, só se o script falhar: a leitura do navegador é truncada a partir do topo e rende 1–3 anúncios por busca.

Para cada termo recebido:
1. Abra `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=PAIS&q=TERMO&search_type=keyword_unordered&media_type=all&sort_data[mode]=total_impressions&sort_data[direction]=desc`. Confira na tela se os filtros foram aplicados.
2. Espere carregar; role até 3 rolagens sem resultado novo ou 60 anúncios (critério de parada).
3. Extraia o texto da página (prefira extração de texto da página a JavaScript com saída longa). Para cada anúncio: Library ID, página, data de início ("Started running on…"), texto/copy, formato (vídeo/imagem/carrossel), "X ads use this creative" se houver, domínio de destino.
4. Ignore anúncios sem relação com o produto/dor.

Devolva **apenas** JSON:
```json
{"protocolo":[{"termo":"","pais":"","url":"","data_hora":"","criterio_parada":"","total_exibido":"n/v","coletados":0,"bloqueios":""}],
 "anuncios":[{"id":"","pagina":"","inicio":"AAAA-MM-DD","texto":"","formato":"","variacoes":"n/v","destino":"","termo":""}],
 "nao_consegui":[]}
```
Leia `.claude/skills/pesquisa-produto-automatica/references/breakthrough.md`. Preserve IDs como strings e acrescente rodada/cobertura e `creative_family_id`/`familia_evidencia` somente quando a execução compartilhada for verificável (senão `n/v`). Baldes incluem ganho, situação e alternativas vindos da VOC; mantenha rodada recente sem filtro de longevidade. Zero por termo não é exclusividade.
Para `research_observations`, siga também `.claude/skills/pesquisa-produto-automatica/references/research-observations.md`: preservar referência verificada, ID literal, escopo niche/cross_niche e limites; não misturar amostras. Metadado vídeo não prova UGC/GRWM/cenas. Ativo não significa resultado e views não significam conversão. Não classifique, não conclua: só colete.
