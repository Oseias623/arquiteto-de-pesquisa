# Síntese acionável: cobertura e verificação

## Cobertura preservada e lacunas tratadas
- **Já coberto:** legenda não valida anúncio; fala/visual separados, observações com IDs e denominadores, contraprovas, claims com suporte, rotas com prova e efeito na escrita, autoria separada. Coletores e esses contratos não foram reimplementados.
- **Lacunas:** priorização comparativa dos públicos e ação na comunicação; desejo indevidamente reduzido à dor invertida no sintetizador e na legenda/cabeçalho do XLSX; explicação suportada para objeção racional; apoio factual ao CTA; característica → capacidade → benefício em serviços, com prova contextualizada.
- **Rotas:** até três, não mínimo. Explicar a contribuição incremental entre rotas e eventuais ausências, sem gerar ideias para completar quantidade. Formato diferente não significa conceito novo.
- **Leva:** análise somente quando trazida ou solicitada. Justificar cada vaga e aprendizado, permitindo público repetido com hipótese diferente. Proteger/aprofundar/explorar são funções justificáveis, não quotas; nenhuma performance é presumida.
- **Brief:** permanece sob pedido e sem copy autoral. O mapa de apuração distingue variação controlada de teste de conceito; não exige variável única para todo experimento. Perguntas e ordem preservadas.

## Saída e compatibilidade
Regras detalhadas e mapeamento ficam em `references/research-observations.md`. Prioridades usam `publicos.blocos`; resumo, fontes, oferta e bloqueios usam campos já renderizados em `comece_aqui`. Análise de leva, se acionada, usa outro bloco na mesma aba. Nenhuma aba, questionário ou campo estrutural novo. `serve` mantém seu domínio; escolhas autorais continuam vazias. O renderer mudou somente textos de orientação. O modo incremental existente continua append-only para os blocos de auditoria: não atualiza automaticamente a síntese das abas humanas de uma base anterior.

## Verificação offline executada
- Python 3 com `openpyxl==3.1.5`: `python -m unittest discover -s tests -v` → **38 testes, OK** (34 existentes + 4 novos).
- O Python padrão não tinha openpyxl; execução usou ambiente de testes separado já preparado, sem alterar dependências do projeto.
- `tests/test_synthesis_delivery.py`: correspondência entre colunas documentadas e fixture; readback de conteúdo em abas existentes; desejo positivo sem dor; oferta/objeção/serviço; autoria vazia; presença/ausência do bloco de leva conforme entrada; zero/uma/três rotas aceitas e aviso acima do limite.
- Smoke CLI com fixture **SINTÉTICA**, sem coleta: gerou e releu XLSX com 12 abas. Prioridade, desejo, apoio ao CTA e autoria vazia conferidos. JSON/XLSX em `evidence/` (ignorado).
- Dois avisos esperados no smoke parcial: nenhuma referência de anúncio e quadro de concorrentes vazio. Não foi alegada pesquisa completa nem aprovação em `--estrito`.
- `git diff --check` sem erros. Fixtures novas usam apenas conteúdo sintético e `example.invalid`; nenhum dado de cliente, credencial, material privado ou feedback pessoal foi adicionado.

## Limites
Testes textuais verificam presença de instruções, não obediência futura de LLM. Readback verifica serialização, não mérito das recomendações, prova científica, causalidade ou resultado de marketing. Não houve coleta online, experimento de campanha, QA visual em aplicativo nem roundtrip Google. Não houve instalação/atualização do runtime da skill. Alterações ficam no código-fonte para revisão.
