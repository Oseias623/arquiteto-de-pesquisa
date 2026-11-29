# Escolher → pesquisar → brief externo

## Camada humana e fonte
Quatro abas verdes opcionais: COMECE AQUI → Ângulos para escolher → Mapa para escrever → Brief do anúncio. Base original azul preservada, inclusive extensões e autoria amarela. Localizar por nome/ID, não por posição. Não mostrar JSON, códigos ou campos técnicos no painel humano. A cor azul não autoriza sobrescrever autoria.

Vinte ideias NÃO significam vinte ângulos. Agrupar por desejo/crença e argumento, com evidências e contraprovas; formato, narrador e hook são dimensões de execução. A quantidade de famílias nasce da pesquisa, não de uma lista fixa por produto. Manter mapping interno completo das ideias, inclusive desativadas, sem apresentá-las como rotas prontas. Registrar status proposto/investigar/bloqueado e revisão independente. Nenhum desses rótulos comprova performance.

Escolha humana começa vazia. Pedido explícito atual prevalece; em caso de conflito com campos anteriores, confirmar só o conflito e preservar os campos. Não escolher tacitamente. Seleção não aprova publicação. Não há IA nas células: fórmula de referência não reclassifica ângulos nem reescreve argumentos.

## Extração para o avaliador externo
Recuperar pesquisa existente; perguntar apenas fatos/decisões indispensáveis ausentes. Uma versão = um conceito. Resolver gates materiais antes de apresentar uma rota executável. Apoio interno e documento externo são entregas diferentes, não sincronizadas automaticamente.

Brief em inglês, perguntas de `brief.md`, Psychology → Production → CTA. Explicar observação → hipótese → escolha → teste. Achados contextualizados devem justificar público, desejo, argumento, avatar, formato, edição/som, gancho visual e destino. Uma opção de gancho visual novo é hipótese de produção, não hook escrito em nome do autor. Preservar contraprovas e desconhecidos; não substituir evidência por “chama atenção” ou “gera credibilidade”.

O avaliador não precisa abrir a pesquisa: sem nomes de abas, células/linhas, códigos internos ou “veja a planilha”. Links públicos pertinentes podem acompanhar, nunca substituir, explicações. IDs, verbatim privado e rastreabilidade ficam no mapa interno. Não anexar pesquisa privada ao portfólio por padrão. Não gerar headline, hook, roteiro, body ou CTA autoral sem solicitação específica.

Consciência ≠ sofisticação; ingrediente ≠ mecanismo; aplicação ≠ eficácia; anúncio longevo ≠ vencedor. Casting não demonstra demografia vencedora. Narradora não vira usuária real. Oficial não é prova independente. Nenhuma escolha cria promessa, testemunho, superioridade ou causalidade.

## Helpers locais (não runtime)
`scripts/human_delivery.py` oferece funções importáveis:
- `menu_rows(source)`: lê `families` e `ideas` fornecidos, agrupa por relação explícita. Não classifica semanticamente.
- `build_human_layer(base, output, source)`: copia XLSX para saída nova com quatro abas humanas. Mapa e brief são shells explicitamente pendentes, não pesquisa ou síntese fabricada. Rejeita nomes já existentes. Não atualiza Google.
- `render_external_brief(sections)`: formata prosa já preparada em Psychology/Production/CTA, rejeita padrões conhecidos de navegação interna e exige marcadores Observation/Hypothesis/Choice/Test. Não traduz, não verifica verdade, nem garante todas as perguntas ou ausência de qualquer código possível: revisão editorial é obrigatória.

Schema de entrada: cada família tem `id`, `name`, `argument`, `evidence` (lista de achados em prosa), `status` (`proposed`, `investigate`, `blocked`), `review` (`pending`, `independent_reviewed`). Cada ideia tem `id`, `family`, `enabled` booleano e pode preservar `format`, `narrator`, `hook`. IDs ficam no input privado, não nas linhas renderizadas. Ver fixture sintética executável em `tests/test_human_delivery.py`. Manter decisão e fonte completa no registro interno; não inventar revisão independente.

## Segurança, roundtrip e readback
Originais não são sobrescritos. Comparar conteúdo, tipos, estilos, fórmulas, validações, hyperlinks, nomes/ordem e metadados após salvar. Empty inline strings podem mudar para blanks numéricos no openpyxl; o helper reconstitui strings vazias antes de salvar. `outlineLevelCol` pode ser perdido porque o writer deriva o campo do cache das dimensões: preservar esse cache explicitamente. Testes reproduzem ambos, sem mascarar diferenças de tipo.

Objetos proprietários e metadados não cobertos continuam sem garantia. Fórmulas não são recalculadas. Não assumir que XLSX preserva IDs do Google Sheets. Nunca reimportar cegamente o arquivo para substituir uma instância real; nenhum roundtrip Google foi certificado aqui.

Para futura escrita remota autorizada: backup privado, comparar live imediatamente antes, whitelist de alvos, preservar autoria e operações concorrentes. Sheets não tem compare-and-swap por célula; declarar janela residual. Docs: usar controle de revisão e subaba exata. Readback deve verificar conteúdo, estilos e links sem ignorar diferenças globais. Links podem mudar de representação nos text runs, mas URIs devem ser iguais. Não sobrescrever o brief externo atual com apoio interno antigo.

## Referências metodológicas
Schwartz e o modelo DTC são fontes distintas; estes gates são adaptações operacionais. Ponteiros para consulta autorizada: Hot Seat 26/09/2026, Meu processo completo de escrita — Pesquisa, War Room 2, na Comunidade DTC. Não distribuímos transcrições, materiais privados ou pesquisa de cliente; não alegamos nova leitura integral dos cursos nesta implementação.
