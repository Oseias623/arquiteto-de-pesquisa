# Observação → escolha do autor → hipótese de teste

Este contrato corrige a confusão entre famílias de ideias e frequência de anúncios. É uma extensão aditiva do `breakthrough` 2.0, não instala runtime e não migra pesquisas existentes. Vale para Claude Code no Mac e outros agentes, sem exigir VPS.

## Responsabilidades e ordem
1. IA entrega síntese de VOC (frustrações **e** positivos, neutros, ambivalentes e contraprovas), público/situações e proposta de consciência com limites. Consciência é inferência revisável, não escolha autoral nem prova de sofisticação.
2. IA descreve **padrões observados** de ângulos, big ideas, hooks e formatos, com fontes, contagem, denominador, cobertura e limitações. Não substitui este trabalho por um menu de ideias.
3. O autor examina esses achados e anúncios de **outros nichos** e escolhe conceito, formato, narrador e execução/produção. As referências cross-niche inspiram produção; não entram na frequência do nicho pesquisado. Não forçar uma lista fechada de famílias.
4. Só após decisões explícitas, IA organiza a hipótese de teste e o brief pedido: evidência → escolha do autor → hipótese/teste. Antes disso pode preencher as partes de pesquisa, deixando produção pendente. Nunca escolher espelho, GRWM, narrador ou cenário e depois inventar justificativa.

## Aba `0 - Comece aqui` e rotas
As 3 rotas da aba 0 são `hypotheses` com status `suggested`: quem + ideia + tese, cada tese presa a observações (frases, anúncios, lacunas contadas) e com "o que pode derrubar". Formato e destino ali são sugestão marcada como hipótese; a coluna *Sua escolha* fica vazia. Isso não autoriza escolher produção pelo autor nem escrever gancho ou body. O mapa de públicos × consciência e a leitura de sofisticação são `research_observations` interpretadas (propostas revisáveis), não decisão.

## Três coleções distintas
- `research_observations`: achados da amostra, não ideias geradas.
- `hypotheses`: sugestões editoriais explicitamente `suggested`, `investigate` ou `blocked`. Quatro famílias e vinte ideias continuam hipóteses; **20 ideias não são 20 ângulos observados**. Não recebem `count`, `denominator` ou `frequency`. Sugestão não é decisão do autor.
- `author_decisions`: `{}` até escolha explícita; depois objeto com `status: confirmed_by_author`, `source` (registro da decisão real) e somente campos escolhidos pelo autor. `concept`, `format`, `production` são necessários para o brief externo executável. Não preencher ausentes por inferência nem sobrescrever campos já preenchidos. Mudança pede confirmação do conflito, não reescrita silenciosa.

`decisoes` legado permanece para diagnóstico/hipóteses de pesquisa; seus gates **não** autorizam autoria. Nenhuma migração automática de `decisoes`, `families`, `ideas` ou fórmulas para `author_decisions`.

## Schema executável de observação
`research_observations` é um objeto:
- `sampling_unit`: literalmente `unique_ad_id` (o helper só calcula essa unidade).
- `scope`: `niche` **ou** `cross_niche`, nunca misturados. Para dois escopos, mantenha objetos/arquivos separados e normalize cada um; não some as amostras.
- `limitations`: lista não vazia de limites de seleção, cobertura, período/país, texto/áudio/visual e vieses. Explicar que a amostra não representa todo o mercado.
- `sample`: registros `{ad_id, scope, reference, verified}`. IDs strings literais; `reference` URL da fonte lida; `verified: true` é declaração de revisão pelo coletor, não verificação independente do programa. Só referências revisadas e elegíveis para a análise entram. Duplicatas idênticas são eliminadas; registros conflitantes do mesmo ID falham para revisão. Brutos não revisados ficam fora e são reportados na cobertura.
- Cada registro pode ter `visual_verified: true` e `visual_reference` (URL do vídeo/frame realmente examinado). Fala/transcrição, copy e metadado “vídeo” não comprovam UGC, GRWM, cena, gesto ou ritmo. Sem exame visual: formato visual `unknown`/`n/v`, não completar quotas de classificação.
- `patterns`: `{pattern_id, dimension, label, ad_ids}`. Dimensões aceitas: `angle`, `big_idea`, `hook`, `visual_format`, `proof`, `offer`, `mechanism`. `ad_ids` aponta para membros da amostra; classificações precisam ser justificadas nas fontes. IDs repetidos contam uma vez por padrão. Um anúncio pode ter múltiplas tags: a soma dos padrões pode exceder N.
- O helper recalcula `count`, `denominator`, `references`, `scope`, `sampling_unit`, `status` e `unknown_count`. N é o conjunto de anúncios únicos elegíveis da mesma amostra; para `visual_format`, só os visualmente verificados. Denominador zero → `count: null`, `status: unknown`, nunca 0% inventado. IDs propostos sem visual ficam em `unverified_ad_ids` para auditoria, não como achado. Com amostra elegível e zero ocorrências: `not_observed_in_sample`, jamais exclusividade.

Contar marcas e famílias criativas separadamente, com unidade própria e prova de deduplicação; não dividir ocorrências em anúncios por número de famílias. Dois IDs do mesmo vídeo podem ser dois anúncios, **não** duas provas independentes. Frequência de anúncio não mede adesão de pessoas, intenção de compra ou conversão. Views/likes não são vendas; ativo/longevo não é vencedor. Não atribuir performance sem resultados verificados.

`hypotheses` é lista com `hypothesis_id` único, `status` explícito e `observation_ids` resolvidos em `patterns`. Pode acrescentar racional, rival, contraprova, dados ausentes e proposta de consciência; sugestões de execução ficam aqui, nunca nos campos autorais. VOC/claims conservam seus contratos próprios e IDs, não viram anúncios no denominador.

## Entrega e compatibilidade
- `normalizar_breakthrough` valida a extensão opcional sem alterar o input; dados legados continuam aceitos, mas não são elevados automaticamente a observações verificadas.
- `montar_planilha.py`: bloco de auditoria `research_observations` em B-E; `hypotheses` e `author_decisions` em blocos distintos em F. Append-only com `--base` e saída nova; não altera as células originais. Blocos existentes exigem revisão manual. Não é classificador semântico.
- `human_delivery.menu_rows`: quando há `research_observations`, apresenta padrões e n/N, nunca contagens de ideias. Entrada legada `families/ideas` é identificada como hipótese, não frequência.
- `build_human_layer`: mantém nomes de abas legados por compatibilidade, mas o título do painel informa “Padrões observados na amostra”. Síntese fornecida em `research_summary` (chaves e prosa) pode preencher mapa de VOC/público/consciência sem escolher produção. Não gerar pesquisa a partir de vazios. Campos autorais novos vazios; existentes preservados no original. Saída sempre nova, nomes humanos existentes rejeitados.
- `render_external_brief(sections, author_decisions=..., internal_identifiers=())` exige decisões explícitas e completas, além de prosa inglesa autossuficiente em Psychology → Production → CTA. Marcadores ordenados em Psychology: `Observation:` → `Choice:` → `Hypothesis:`; `Test:` obrigatório. Não exportar IDs, códigos/células ou “veja a planilha”. Passe IDs/células internos conhecidos em `internal_identifiers` para bloqueio literal; detecção contextual não confunde B12/D3/SPF50 com navegação. Escolhas/source com placeholders desconhecidos ou pendentes são rejeitados. Sem headline, hook, body, roteiro ou CTA autoral completo. Placeholders explícitos como unknown/n/v/To be defined não completam decisões. Informar tokens privados em `internal_identifiers` para bloquear códigos ambíguos como A17; termos legítimos B12/D3/SPF50 não são proibidos por parecerem células. Navegação contextual e intervalos continuam bloqueados.
- Validação estrutural não comprova veracidade de fontes, aprovação autoral, correspondência semântica do brief ou consentimento. Revisão humana precisa conferir tudo isso e contraprovas. Não alegar QA visual, performance ou roundtrip Google pelos testes offline.

Fixtures sintéticas em `tests/test_research_observations.py`. Nenhum anúncio real, ID de Google ou transcrição privada deve entrar no Git. Não há escrita remota nestes helpers.
