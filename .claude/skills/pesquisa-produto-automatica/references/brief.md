# Brief (etapa 2) — modelo do usuário

Faça o brief **só quando o usuário pedir**, e um brief por anúncio, ou seja, por hipótese de teste. Fontes: pesquisa verificada, decisões explícitas do autor e referências cross-niche examinadas, separadas das frequências do nicho. Não invente dados. Leia `research-observations.md` e separe `research_observations`, `hypotheses` e `author_decisions`. Pesquisa pode ser preenchida antes; conceito, formato e produção ficam pendentes até o autor escolher. Brief executável e hipótese de teste vêm depois da escolha, não antes.

Leia `breakthrough.md` e `ux-brief-externo.md`. Preserve autoria: não preencher `sua versão` nem redigir anúncio. Mantenha `concept_id`, versão, status, decision_ids e claim_ids/gates SOMENTE no mapa interno privado. O brief externo é autossuficiente: nunca inclui códigos, células, nomes de abas ou instruções para consultar a planilha. Mudança de conceito exige nova versão e escolha do autor.

## Modelo (perguntas literais, nesta ordem)

```
Psychology →
Who is this ad speaking to?
What level of awareness is this audience at?
What is the central idea of this ad?
What evidence led me to this idea? Why is this hypothesis worth testing, and why might it work?
What objection or belief must this ad address?
Which product claims can we support, and what evidence supports them?

Production →
What avatar will I use in this ad? Why?
What format will I use in this ad? Why?
Which visual reference will I use, and what evidence supports it?
  (até 4 referências, uma por linha)
New test (describe it here)
What exactly are we testing, against what comparison, and which metric will guide the next decision?

CTA →
Which advertorial or landing page should this ad lead to?
```

Uma pergunta sem resposta sustentada pela pesquisa fica como `To be defined`, com uma linha dizendo o que falta. Não invente.

## Mapa INTERNO de apuração (não exportar esta tabela)

No documento externo, explique achados e contraprovas em prosa contextualizada. A observação informa público e argumento; registre depois a escolha explícita do autor e só então a hipótese/teste. Não selecionar avatar, espelho ou formato pela IA e justificar a posteriori; não basta apagar os códigos nem usar razões genéricas como “gera credibilidade”. Pesquisa bruta não é requisito para o avaliador externo.

### Como apurar cada pergunta
| Pergunta | De onde sai na planilha | Regra |
|---|---|---|
| Who is this ad speaking to? | VOC equilibrada e padrões observados | público/situação/desejos, incluindo positivos, neutros e contraprovas; limites da amostra |
| Level of awareness | voz do cliente (o que já tentaram), padrões | proposta revisável, não escolha autoral. Schwartz: inconsciente · consciente do problema · da solução · do produto · totalmente consciente, com o porquê |
| Central idea | decisão explícita do autor após pesquisa | não promover pista/lacuna automaticamente a conceito; sem copy pronta |
| Evidence / why test | F › lacuna escolhida, aba A, Amostra, voz | separe **FATO** (com ID ou link) × **INTERPRETAÇÃO** × **HIPÓTESE** |
| Objection or belief | voz do cliente (objeções, marca) | 1–2 objeções, com frase verbatim e link; dúvida racional requer prova pertinente + explicação do mecanismo suportado, ou pendência explícita (ver síntese em `research-observations.md`) |
| Product claims + evidence | aba Produto | declaração oficial literal + fonte + claim_id, suporte/condições e gate; asterisco não substitui documentação; liste bloqueados |
| Avatar | escolha do autor + referências visuais examinadas | não inferir narrador pela VOC; pendente sem escolha |
| Format | escolha do autor após padrões e referências cross-niche | formato/duração/estrutura escolhidos; transcrição não prova cenas, UGC ou GRWM |
| Visual reference | aba A / Transcrições | até 4 referências: link `?id=`, marca, dias rodando e o que copiar (gancho visual, texto na tela, ritmo) |
| New test | F › hipótese de teste | distinguir variação controlada (variável delimitada × controle) de teste de conceito (argumento/conjunto coerente × comparação, sem atribuir causalidade a cada elemento); declarar delta e aprendizado incremental, métrica principal e regra de decisão |
| Landing page | aba Produto (loja de afiliado), padrões de CTA | URL coerente com a oferta; benefício sustentado, condições, redução de risco, urgência/escassez reais e fontes (ou ausência explícita), sem CTA autoral; se não houver advertorial, diga isso e use a página do produto na loja |

Antes de fechar o brief, confira se tudo o que ele recomenda (outro produto da linha, proteção, kit) está à venda no país e é declarado no rótulo. Não chame um teste de "mecanismo" (ver `advertorial.md`, lições 3, 4 e 9).

Valem as regras de `regras.md`: nada de palavras proibidas, frases de cliente sem autor e claims só da página oficial. Para afiliado, anote a divulgação obrigatória (FTC nos EUA).

## Guia de raciocínio, não copy
Dentro de Psychology, explicite desejo positivo e rival, identificação e crença, consciência e **sofisticação** separadas (com evidência/limite). Mostre premissa → conclusão e contraprova. Diga que pergunta cada bloco resolve: abertura, ponte, corpo, prova, oferta. Production e CTA permanecem no mesmo conceito, rastreado por `concept_id` apenas no mapa interno; narrador/apresentação não vira depoimento sem origem, uso real e autorização. Deixe redação com o autor.

## Idioma
**Tudo em inglês**, perguntas e respostas, para passar direto a criador ou editor americano. Frases de cliente e claims ficam verbatim. Os rótulos FATO, INTERPRETAÇÃO e HIPÓTESE viram FACT, INTERPRETATION e HYPOTHESIS. Use outro idioma só se o usuário pedir.

## Entrega
1. Escreva `pesquisas/[produto]/Brief [n] - [short idea].md` em Markdown: `##` para Psychology, Production e CTA, pergunta em **negrito**, listas com `-`, e o asterisco de nota escapado como `\*`.
2. Somente com escopo de escrita autorizado, suba como **Google Doc na pasta do produto** no Drive, ao lado da planilha. Use um upload multipart com a origem `text/markdown` e o destino `application/vnd.google-apps.document`, e o mesmo token do `gcloud` do `subir_drive.py`. O Drive converte títulos, negrito e listas.
3. Releia o alvo exato (documento e subaba): confira conteúdo, estilo e preservação fora do escopo. Use controle de revisão quando disponível. Não pode sobrar Markdown cru; asteriscos literais devem ser preservados. Não substituir silenciosamente um brief externo atual pelo apoio interno antigo.
