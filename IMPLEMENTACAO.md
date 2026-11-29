# Breakthrough e UX/brief externos — implementação

Status: desenvolvimento local testado; publicação somente por branch/PR. Sem merge, instalação de runtime, cron, nova coleta ou escrita Google.

## Base e mudanças
Base upstream: `774e3d47d4e4f1b01ed49710a939e1563da62ebe`.
Branch: `dev/breakthrough-evidence-contract`.

- Filtro real de VOC inclusivo, contexto/relevância sem exigir dor, diversidade antes de likes, auditoria de cortes e literais preservados.
- Contrato aditivo 2.0 de evidências, claims e decisões. Gates conservadores, contraprova e consciência/sofisticação separadas.
- Gerador legado de dez abas preservado; incremento em cópia conserva extensões, incluindo fixture com treze abas, fórmulas, IDs como texto, dropdowns e autoria.
- Camada humana opcional em quatro abas verdes sobre a base azul; menu nasce dos dados de famílias/ideias, não de produto fixo. Mapas/briefs não são gerados automaticamente: shells pendentes declarados.
- Brief externo separado do mapa interno: inglês, Psychology/Production/CTA, achados e contraprovas em prosa justificando observação → hipótese → escolha → teste. Nenhuma copy autoral produzida.
- Correções de roundtrip para strings inline vazias e `outlineLevelCol`, com regressões sintéticas.

## Verificação reproduzível
`python -m unittest discover -s tests -v` em ambiente de desenvolvimento com `requirements-dev.txt`.

Baseline recebido: nove testes passando. Suíte ampliada: treze testes, incluindo agrupamento de vinte ideias sintéticas em uma família, rejeição de referências internas no brief e preservação de treze abas ao acrescentar quatro guias. Novos comportamentos tiveram RED por helper ausente; a regressão de strings vazias reproduziu `inlineStr → n` antes da correção. `outlineLevelCol` é conferido explicitamente. Não há suíte no upstream base.

Também executar `git diff --check`, revisão do diff e aplicação do patch em checkout temporário do SHA base. Evidência de execução fica local e ignorada em `evidence/`, não contém pesquisa no commit.

## Limites e promoção
Regex de intenção é pista lexical, não diagnóstico. Validador de brief verifica estrutura/padrões conhecidos, não qualidade editorial, língua, verdade ou todos os códigos possíveis. Classificação de famílias e revisão independente são entradas humanas, não inferências automáticas. Nenhum resultado comercial foi testado.

openpyxl não garante objetos proprietários, caches de fórmula ou equivalência de todos os metadados. As duas regressões corrigidas não tornam o script um migrador geral. Somente saídas novas; repetir incremento ou camada humana existente exige revisão manual. Import/export Google, UI nativa, runtime Mac/VPS e corpus real não foram validados. Não instalar nem importar em produção sem aceite separado e comparação da instância real em cópia.

Fixtures são sintéticas de papelaria. Nenhum ID privado Google, comentário real, snapshot, token ou transcrição de curso foi adicionado. Histórico upstream pode conter exemplos próprios; este incremento não transporta arquivos privados do piloto.
