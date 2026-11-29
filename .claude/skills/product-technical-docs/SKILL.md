---
name: product-technical-docs
description: Produz e confere a documentação de produto e técnica da feature como redatora técnica staff: resumo de produto e release notes para não técnicos, guia do usuário e FAQ, documentação técnica por tipo (Diátaxis), contratos de API e eventos (OpenAPI, AsyncAPI, JSON Schema) ligados às operações da spec, runbook operacional com seções fixas, changelog no formato Keep a Changelog com SemVer, README e variáveis de ambiente, ADRs e diagramas C4 em Mermaid. Verifica o que está escrito contra o código real com docs_check.py. Use ao concluir uma feature, ao alterar comportamento, API, configuração ou operação, antes do PR, ou quando pedirem documentar, README, release notes, runbook, manual, API docs ou diagramas.
---
# Documentação de Produto e Técnica

## Fronteira
Esta skill é dona da **documentação publicada**: o que o usuário, o operador e o integrador leem (ver `docs/guardrails/agent-boundaries.md`). Não define o comportamento (spec), não decide a arquitetura (ADR da arquitetura), não escreve o código e não altera o contrato que ela mesma documenta: se o contrato está errado, a correção é do dono do código. Documentação que descreve algo que não existe é defeito da entrega.

## Regra de ouro
A fonte da verdade é a **spec aprovada somada ao código real**. Antes de escrever, leia o código. Depois de escrever, rode o `docs_check.py`, que confere o texto contra o código. Documentação que não passa na checagem não sai.

## Procedimento
1. **Leia a spec e o código** da feature. Anote o que de fato foi entregue; desvios da spec já estão em CR ou AR.
2. **Escreva o resumo de produto** (`docs/specs/<f>/product.md`, modelo em `templates/product.md`), na linguagem do usuário (`references/release-notes-para-negocio.md`). Símbolo citado entre crases deve existir no código.
3. **Documentação técnica por tipo** (`references/diataxis.md`): tutorial, how-to, referência e explicação em textos separados. Diagramas em Mermaid (`references/diagramas-c4-mermaid.md`).
4. **Contrato**: publique em `docs/specs/<f>/contracts/` (OpenAPI, AsyncAPI ou JSON Schema) com cada operação OP-xxx da spec (`references/contratos-de-api-e-eventos.md`).
5. **Runbook**, quando há flag ou operação alterada: `docs/runbooks/<servico>.md`, com as oito seções fixas (modelo em `templates/runbook.md`; método em `references/runbook-sre.md`).
6. **Changelog**: entrada em `CHANGELOG.md` sob `## [Unreleased]`, com o ticket (`references/keep-a-changelog.md`).
7. **README e variáveis de ambiente**: cada variável lida no código, com nome, propósito, formato e se é segredo. `.env.example` sem valores (`references/readme-e-variaveis-de-ambiente.md`).
8. **Decisões técnicas**: ADR para cada decisão com consequência de longo prazo (`references/adr-e-decisoes-tecnicas.md`).
9. **Verifique**: `python .claude/skills/product-technical-docs/scripts/docs_check.py --feature-dir docs/specs/<f> --root . --today AAAA-MM-DD`.

## O que o verificador bloqueia
Seção obrigatória do resumo ou do runbook ausente · flag citada que não existe no código · variável lida no código sem documentação · valor em nome de segredo no `.env.example` · operação da spec sem contrato publicado · feature ausente do changelog ou changelog sem `Unreleased` · link local quebrado · diagrama sem fechamento · dado pessoal ou segredo nos documentos.

Importantes: símbolo citado que não existe no código, operação da spec ausente do contrato, débito sem ticket na mesma linha, data relativa.

## Teste de leitura
Antes de publicar, uma pessoa de suporte ou de operação lê o resumo e o runbook. Se não consegue responder "o que eu digo ao cliente?" ou "o que faço às três da manhã?", o texto não está pronto. Esse teste é humano e não entra no verificador.

## Regras de escrita
- Exemplos executáveis e testados. Comandos copiáveis, sem segredo.
- Dados sintéticos e `example.com`. Nunca dado pessoal real.
- Datas absolutas, nunca "amanhã" ou "semana que vem".
- Limitações e débitos conhecidos, cada um com ticket na mesma linha.
- Português brasileiro, salvo quando o público exigir outro idioma.

## Portão G7 (documentação)
`docs_check.py` sem bloqueante. Ressalvas (importantes) são resolvidas antes da entrega. A checagem entra no G7 junto com `flow_check.py` (ver `sdlc-flow`).

## Referências
| Arquivo | Uso |
|---|---|
| `references/diataxis.md` | Quatro tipos de documentação e a pergunta de cada leitor |
| `references/docs-como-codigo.md` | Documentação no repositório, revisada e verificada |
| `references/keep-a-changelog.md` | Changelog e SemVer |
| `references/release-notes-para-negocio.md` | Linguagem para não técnicos e teste de leitura |
| `references/runbook-sre.md` | Runbook acionável, seguro, verificável e curto |
| `references/contratos-de-api-e-eventos.md` | OpenAPI, AsyncAPI e JSON Schema ligados à spec |
| `references/adr-e-decisoes-tecnicas.md` | ADR com contexto, consequências e reversibilidade |
| `references/diagramas-c4-mermaid.md` | Modelo C4 e diagramas em Mermaid |
| `references/readme-e-variaveis-de-ambiente.md` | README e configuração de 12 fatores |
| `references/verificacao-de-documentacao.md` | O que é verificado e o que é revisão humana |
| `references/metodologias-e-referencias.md` | Fontes e contribuição de cada uma |
| `scripts/docs_check.py` | Confere o texto contra o código e a spec |
| `templates/product.md` e `templates/runbook.md` | Modelos de resumo de produto e de runbook |
| `examples/feature-exemplo/` | Documentação completa que passa na checagem |
| `examples/incompleto/` | Documentação com lacunas de código, links, segredos e contrato |
| `examples/test-docs.sh` | Teste reproduzível com 14 casos |

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `docs_check.py` aponta flag documentada que não existe no código | Nome errado ou flag ainda inexistente | Corrija o nome pela busca no código; se a flag não existe, remova do texto |
| Variável de ambiente lida e não documentada | README desatualizado | Acrescente nome, propósito, formato e se é segredo |
| Link local quebrado ou diagrama sem fechamento | Caminho relativo errado ou bloco `mermaid` aberto | Corrija o caminho; feche o bloco do diagrama |
| Segredo com valor no `.env.example` | Exemplo copiado de ambiente real | Deixe a variável sem valor e rotacione o segredo exposto |
| Operação da spec sem contrato publicado | Contrato não gerado | Publique em `contracts/` com o OP-xxx no operationId |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.

## Não faz
Descreve comportamento que não existe no código · inventa flag, variável ou operação · publica segredo ou dado pessoal real em exemplo · escreve release note para o desenvolvedor em vez do usuário · altera contrato para acompanhar a documentação · deixa diagrama sem fechamento ou link quebrado.
