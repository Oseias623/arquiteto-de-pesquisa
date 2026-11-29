# Contrato Breakthrough 2.0 — aditivo, não instalação

O JSON legado continua válido; não renomear/remover chaves. O orquestrador reúne campos novos em `pesquisa.json.breakthrough`. Rótulos, gates e IDs são adaptações operacionais, não fórmulas literais de Schwartz.

## Perguntas antes da coleta
Ler produto/VOC/brief anteriores. Registrar decisão pendente, respostas conhecidas e orçamento de rodadas. Perguntar apenas o que falta. Ângulo inicial é hipótese. Buscar em linguagem natural, sem exigir dor ou jargão: ganho desejado, rotina, dúvida, satisfação, crítica, identificação, alternativas/não agir. Ex.: `[categoria] happy with results`, `favorite [categoria] routine`, `worth switching`, `what would convince you`. Adaptar ao produto; não importar automaticamente exemplos de saúde.

## Evidências (coleção `evidencias`)
Cada item preserva chaves antigas `frase`, `tema`, `fonte`, `sobre`, `data`, quando existentes, e acrescenta `evidence_id` string estável, `texto_completo_disponivel`, `excerto` contínuo, `contexto`, `permalink`, `coletado_em`, `data`, `canal`, `termo`, `idioma`, `pais`, `objeto` (produto/marca/categoria/modelo comercial), `situacao`, `solucao_atual`, `acao_declarada`, `resultado_relatado`, `limite_acesso`, `grupo_duplicacao` e `diagnostico` separado.

Não preencher desconhecidos por suposição: `n/v`. País da busca não é país do autor. Texto disponível não prova acesso ao comentário completo; declarar truncamento. Sem nomes/handles desnecessários. `edicao` registra remoção de menção inicial para privacidade; excerto nunca é paráfrase. Cada evidência conta uma vez, várias tags não são várias pessoas; mesmo tópico não é amostra independente.

`diagnostico`: `concept_tags`, decisão apoiada/contrariada, inferência, confiança justificada, hipótese rival. As tags lexicais do filtro são pistas de seleção, **não sentimento ou diagnóstico semântico** (inclusive negações); revisar no contexto. Intensidade, persistência e distribuição são avaliações qualitativas com limites, nunca soma de score/likes nem validação de mercado.

O filtro real é `scripts/voz_cliente/filtrar.py`, chamado por `coletar.py`. Aceita relevância pelo texto ou contexto conhecido com primeira pessoa, não exige dor nem emoção. Diversidade de intenções antecede ranking; fonte/marca e teto por tópico continuam critérios de seleção, não garantias de quota quando N é insuficiente. `score_min` permanece na assinatura por compatibilidade, mas não exclui observações relevantes. `contagens.auditoria` explica descartes e cortes; cortes de candidatos seguros incluem literal/permalink para revisão. Spam/PII rejeitados não são republicados. Ler amostra dos cortes relevantes antes de concluir ausência. Longos, idioma e heurísticas continuam limites declarados; reabrir brutos localmente quando necessário e autorizado.

Preservar sucesso do concorrente, ambivalência, aceitação e não agir. “Finished 2 bottles” não significa desistência. Retorno apesar da constância contradiz explicação de abandono: rotina é instrução, não causalidade. Relato de consumidor não é prova de eficácia.

## Produto (coleção `claims`)
Campos: `claim_id`, `declaracao` literal, `fonte`, `caracteristica`, `processo_alegado`, `mecanismo`, `medida`, `resultado`, `condicoes`, `limitacoes`, `suporte` (lista de strings que identificam documentos; não aceita objetos/números; placeholders como `n/v` permanecem bloqueados), `desconhecidos`, `implicacao`, `gate`.
- Oficial é declaração, não prova. Ingrediente ≠ mecanismo; medida ≠ benefício visível; uso ≠ eficácia.
- Sem suporte: `bloqueado_sem_suporte`; documento listado: `pendente_revisao_documental`. O código nunca autoriza publicação. Gates enviados pelo modelo são recalculados.
- Se o documento material falta, não elevar o claim só porque há asterisco ou orçamento esgotado.

## Concorrência
Preservar Library ID literal, adicionar `creative_family_id`, `familia_evidencia`, rodada e cobertura. Só agrupar mesma execução quando demonstrada; desconhecido = `n/v`. Contar anúncios, marcas e famílias separadamente. Dois IDs do mesmo vídeo não são duas provas. Ausência num termo é ausência naquele recorte, não exclusividade. Consciência = conhecimento demonstrado na situação; sofisticação = hipótese sobre exposição às promessas e reação do público. Longevidade e variedade de anúncios não bastam para a segunda. Campo ausente não herda o valor do outro.

## Diagnósticos legados (coleção `decisoes`, não autoria)
Para novas pesquisas, leia `research-observations.md` e separe `research_observations`, `hypotheses` e `author_decisions`. `decisoes` legado não constitui escolha do autor; nunca promover automaticamente seu conceito ou aprovação. Campos autorais novos ficam vazios até decisão explícita.
Campos: `decision_id`, `pergunta`, `resposta_provisoria`, `a_favor`, `contra`, `ausentes`, `escopo`, `hipotese_rival`, `desejo`, `identidade`, `crenca`, `consciencia`, `sofisticacao`, `claim_ids`, `efeito_escrita`, `proximo_dado`, `concept_id`, `aprovacao_autor`.
`a_favor`/`contra` referenciam IDs de evidências ou claims presentes; `claim_ids` só claims. IDs numéricos, duplicados, espaços nas pontas ou referências órfãs falham: não normalizar tokens silenciosamente. IDs de fontes externas, autores e fórmulas citadas não são reescritos.

`contra` não vazio força `revisar_contraprova`; sem contra, `hipotese_pendente`, nunca “aprovado”. Ausência de contra não comprova tese. O sintetizador deve explicar se revisar, restringir ou abandonar a rota, o que poderia derrubá-la e a próxima informação útil. Se não houver resposta sustentada, registrar desconhecido, não fabricar.

## Destino no mesmo workbook
`breakthrough = {"schema_version":"2.0", "evidencias":[], "claims":[], "decisoes":[]}`. Demais campos são preservados. O validador é estrutural/conservador, não avalia mérito científico nem substitui revisão humana.
- Produto recebe claims; Voz recebe evidências; B-E recebe research_observations; F recebe diagnósticos legados, hypotheses e author_decisions em blocos separados após a última linha existente. Não deslocar nem preencher células autorais.
- Sem `--base`, o gerador segue dez abas legadas, com os blocos opcionais.
- Com `--base`, carrega a planilha existente, preserva todas as abas (inclusive G/H/I), escreve só blocos novos e exige saída inexistente. `abas.produto.nome` deve identificar o nome exato quando diferente de `Produto [produto]`.
- Repetir incremento sobre bloco já existente falha para evitar duplicação. Não é migrador de versões nem reconciliação automática. G/H/I só passam intactas; sua geração original não foi localizada no upstream.
- XLSX sem macros; suporte a objetos proprietários não garantido. Comparar readback antes de integrar. Nenhum upload faz parte desse comando.

Exemplo na raiz do checkout:
```sh
python .claude/skills/pesquisa-produto-automatica/scripts/montar_planilha.py pesquisa.json revisao.xlsx --base existente.xlsx
```

## Escrita e parada
Brief apenas sob pedido, mantendo Psychology → Production → CTA. Referenciar `concept_id`, decisões e gates apenas no mapa interno de auditoria. Brief externo: achados e justificativas em prosa autossuficiente, sem códigos/células/nomes de abas (ver `ux-brief-externo.md`). Troca de conceito exige versão/decisão autoral, não mistura silenciosa. Dar funções de abertura/ponte/corpo/prova/oferta, não preencher a copy do autor. Não inventar narrador, uso ou depoimento.
Parar no orçamento acordado quando rodadas delimitadas não mudam aquela decisão, contraexemplos procurados estão registrados e risco residual foi aceito. Não declarar saturação geral. Claim material sem suporte continua bloqueado.

## Verificação local
`python -m unittest discover -s tests -v` com openpyxl instalado em ambiente de desenvolvimento. Fixtures não médicas. Testes provam código/contrato e preservação de células do fixture; verificações textuais dos agentes não provam obediência futura de LLM.
