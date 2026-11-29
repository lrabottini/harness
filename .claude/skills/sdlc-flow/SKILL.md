---
name: sdlc-flow
description: Orquestra o ciclo completo da feature como delivery lead staff (requisito, especificação, arquitetura, cenários, testes red, implementação, segurança e privacidade, revisão, entrega) com matriz de portões que liga cada portão a sua skill, verificador e evidência; máquina de estados com retorno motivado; registro de decisões do processo; CR e AR como parte do fluxo; riscos aceitos com dono e prazo; limite de trabalho em andamento; fechamento com lições; métricas DORA; e flow_check.py para conferir a feature inteira. Use SEMPRE que o usuário pedir uma feature, correção de bug, refatoração, ou disser "implementa", "desenvolve", "cria", "ajusta", "corrige", mesmo sem citar processo. É o ponto de entrada padrão de qualquer trabalho de engenharia.
---
# SDLC Flow

Pasta da feature: `docs/specs/<ticket>-<slug>/`, criada a partir de `templates/`. O `STATUS.md` é o registro dos portões; `decisoes.md` registra toda decisão do processo; `riscos.md` registra riscos aceitos.

## Fronteira
Esta skill é dona do **fluxo**: a ordem das fases, os portões, as decisões do processo e o fechamento (ver `docs/guardrails/agent-boundaries.md`). Não decide o conteúdo de nenhuma fase: cada skill é dona do seu. Não aprova portão humano no lugar de uma pessoa. Não contorna portão.

## Classifique primeiro
| Tipo | Fluxo |
|---|---|
| Feature ou mudança de comportamento | Completo, portões G0 a G7 |
| Bug | Reprodução (G0 simplificado), teste de regressão red (G4), G5, G6, G6b, G7; spec e arquitetura só se a causa for de design |
| Refatoração sem mudança de comportamento | Testes de caracterização (G4), G5, G6, G6b; ADR se mudar estrutura |
| Trivial (texto, config inerte) | G5, G6, G7. Se tocar dado pessoal, autenticação ou dependência, vire fluxo completo |
| Emergencial (incidente em produção) | Conduzido pela skill `incident-response`: correção com revisão posterior obrigatória em até um dia útil; registro de exceção |

## Matriz de portões
| Portão | Fase | Skill | Verificador | Humano | Evidência |
|---|---|---|---|---|---|
| G0 | Requisitos | requirements-analysis | gap_check.py | não | 01-requirements.md, evidence/gap-check.md |
| G1 | Especificação | spec-writing | spec_check.py | **sim** | 02-spec.md, evidence/spec-check.md |
| G2 | Arquitetura | solution-architecture | check_handoff.py | **sim** | 03-architecture.md, evidence/handoff-check.md |
| G3 | Cenários | test-scenarios | scenarios_check.py | não | 04-test-scenarios.md, evidence/scenarios-check.md |
| G4 | Testes red | test-implementation | tests_check.py | não | evidence/tests-check.md, evidence/red.txt |
| G5 | Implementação | feature-development + test-execution | dev_check.py, execution_check.py | não | evidence/dev-check.md, evidence/execucao.md |
| G6 | Segurança e privacidade | security-testing + lgpd-privacy-review | security_check.py, privacy_check.py | DPO para dado sensível | 05-security.md, 06-lgpd.md, evidence/security-check.md, evidence/privacy-check.md |
| G6b | Revisão | code-review | review_check.py | revisor humano | evidence/revisao/REVISAO-NNN.md |
| G7 | Entrega | product-technical-docs + sdlc-flow | flow_check.py | **sim** (PO ou tech lead) | evidence/pr.md, evidence/fechamento.md |

Detalhes e justificativa em `references/matriz-de-portoes.md`.

## Procedimento
1. **Abra a feature**: pasta, `STATUS.md`, `decisoes.md`, `riscos.md` (modelos em `templates/`). Registre a classificação do tipo em `decisoes.md`.
2. **Avance por portão**: cada fase é executada pela sua skill, e o verificador da fase roda antes do portão. Evidência com veredito positivo é gravada em `evidence/`.
3. **Portão humano**: apresente um resumo (o que decidir, riscos, alternativas) e **pare**. Registre a decisão com aprovador de papel real. Silêncio não é aprovação.
4. **Retorno**: quando um achado invalida uma fase anterior, volte ao estágio certo e registre `retorno` com `motivo` e `para`. Nunca volte em silêncio.
5. **Divergência entre papéis**: registre em `decisoes.md` com `escalado a` e `status: aberta`. Divergência aberta trava o portão seguinte (`references/divergencia-e-escalonamento.md`).
6. **CR e AR**: mudança de spec ou de arquitetura durante a implementação é formal. CR ou AR aberto depois de G4 bloqueia a fase (`references/gestao-de-mudanca-itil.md`).
7. **Riscos aceitos**: dono, prazo e reavaliação em `riscos.md`. Risco vencido bloqueia (`references/gestao-de-risco-iso31000.md`).
8. **Limite de trabalho em andamento**: `docs/flow/wip.json` com o limite por etapa. Não puxe nova demanda com a etapa cheia (`references/wip-e-fluxo-kanban.md`).
9. **Fechamento (G7)**: `evidence/fechamento.md` com todos os itens marcados, retroalimentação registrada e lições no registro de decisões (`references/fechamento-e-licoes.md`).
10. **Verificação do fluxo**: `python .claude/skills/sdlc-flow/scripts/flow_check.py --feature-dir docs/specs/<feature> --root . --today AAAA-MM-DD`. Rode ao fim de cada fase.

## Regras de condução
- Nunca avance com portão vermelho. Nunca "resolva" um portão editando o verificador, o limite ou o gate.
- Paralelize o que for independente (segurança, privacidade e revisão em subagentes), mas o portão só fecha quando todos os seus verificadores estão verdes.
- Retorne quando a evidência manda. Retorno é informação útil, não falha de quem executou.
- Ao final, entregue: resumo, artefatos, evidências, riscos residuais, o que **não** foi verificado.

## Métricas
Lead time (G0 até G7) e as quatro métricas DORA (`references/dora-metricas.md`). Gargalo pelo tempo entre portões (`references/restricoes-toc.md`). Desperdício por tipo (`references/desperdicio-lean.md`). Melhoria por ciclo medir, analisar, mudar, verificar e padronizar (`references/melhoria-cmmi.md`). Pronto segue a definição de `references/definicao-de-pronto-scrum.md`.

## Referências
| Arquivo | Uso |
|---|---|
| `references/matriz-de-portoes.md` | Portões, verificadores, evidências e aprovadores |
| `references/maquina-de-estados.md` | Estados, transições válidas e proibidas |
| `references/registro-de-decisoes.md` | Tipos de decisão e campos obrigatórios (ADR de processo) |
| `references/gestao-de-mudanca-itil.md` | Tipos de mudança, CR, AR e CAB |
| `references/wip-e-fluxo-kanban.md` | Limite de WIP e Lei de Little |
| `references/desperdicio-lean.md` | Sete desperdícios aplicados a software |
| `references/dora-metricas.md` | Frequência, lead time, falha e restauração |
| `references/restricoes-toc.md` | Gargalo e cinco passos |
| `references/gestao-de-risco-iso31000.md` | Tratamento e risco aceito |
| `references/melhoria-cmmi.md` | Ciclo de melhoria e maturidade |
| `references/definicao-de-pronto-scrum.md` | Pronto como critério compartilhado |
| `references/divergencia-e-escalonamento.md` | Escada de escalonamento |
| `references/fechamento-e-licoes.md` | Fechamento e lições com efeito |
| `references/metodologias-e-referencias.md` | Fontes e contribuição de cada uma |
| `scripts/flow_check.py` | Verificador da feature inteira |
| `schema/flow-rules.json` | Matriz de portões, estados, limites e itens de fechamento |
| `examples/feature-exemplo/` | Feature completa até G6b, com decisões, riscos e WIP |
| `examples/incompleto/` | Feature com lacunas de ordem, aprovação e registro |
| `examples/test-flow.sh` | Teste reproduzível com 17 casos |

## Verificação
`flow_check.py` sem bloqueante. Ressalvas (importante) são tratadas na fase seguinte. O checador confere: STATUS presente; evidência com veredito positivo para cada portão aprovado; aprovador humano de papel real; portões sem pular; artefato de fase posterior sem portão anterior; decisões registradas; retorno com motivo e destino; divergência resolvida; riscos com dono e prazo vigente; CR e AR fechados depois da implementação; WIP dentro do limite; fechamento completo quando entregue; lead time.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `flow_check.py` aponta portão aprovado sem evidência | Aprovação de palavra | Rode o verificador da fase, grave a saída em `evidence/` com o veredito e só então registre a aprovação |
| Portão humano aprovado por agente | Aprovador inválido | Registre o aprovador de papel real; o agente prepara o resumo e para |
| Portão pulado, ou artefato de fase posterior sem portão anterior | Trabalho fora de ordem | Aprove o portão anterior, ou registre exceção com motivo; remova o artefato adiantado |
| Risco aceito vencido ou sem dono | Risco esquecido | Reavalie com o dono ou feche; defina `dono`, `prazo` e reavaliação em `riscos.md` |
| CR ou AR aberto depois da implementação | Desvio sem decisão | Resolva com o dono do artefato antes de seguir |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.

## Não faz
Decide o conteúdo de uma fase · aprova portão humano · pula portão · volta sem motivo · entrega sem fechamento · aceita risco sem dono e prazo · puxa trabalho com a etapa acima do limite · edita verificador ou gate para passar.
