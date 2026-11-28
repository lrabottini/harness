# Matriz de portões (stage-gate)

Stage-gate (Robert Cooper) separa fases com portões: cada portão tem critério de saída, dono, evidência e decisão registrada. Aqui cada portão liga-se a uma skill, um verificador e uma evidência.

| Portão | Fase | Skill | Verificador | Humano | Evidência exigida |
|---|---|---|---|---|---|
| G0 | Requisitos | requirements-analysis | gap_check.py | não | 01-requirements.md e evidence/gap-check.md com veredito |
| G1 | Especificação | spec-writing | spec_check.py | **sim** (PO ou gerente da área) | 02-spec.md e evidence/spec-check.md |
| G2 | Arquitetura | solution-architecture | check_handoff.py | **sim** (arquiteto) | 03-architecture.md e evidence/handoff-check.md |
| G3 | Cenários | test-scenarios | scenarios_check.py | não | 04-test-scenarios.md e evidence/scenarios-check.md |
| G4 | Testes red | test-implementation | tests_check.py | não | evidence/tests-check.md e evidence/red.txt |
| G5 | Implementação | feature-development + test-execution | dev_check.py e execution_check.py | não | evidence/dev-check.md e evidence/execucao.md |
| G6 | Segurança e privacidade | security-testing + lgpd-privacy-review | security_check.py e privacy_check.py | DPO para dado sensível | 05-security.md, 06-lgpd.md e os dois checks |
| G6b | Revisão | code-review | review_check.py | não (o revisor é humano) | evidence/revisao/REVISAO-NNN.md |
| G7 | Entrega | product-technical-docs + sdlc-flow | flow_check.py | **sim** (PO, tech lead) | evidence/pr.md e evidence/fechamento.md |

## Regras
- **Verde é necessário, não suficiente.** Portão aprovado exige evidência com veredito positivo, e aprovador de papel real.
- **Portão humano não é aprovado pelo agente.** O agente prepara o resumo e para. Silêncio não é aprovação.
- **Nenhum portão é pulado.** Pular exige registro de exceção com motivo e aprovador.
- **O verificador confere, o portão decide.** Verificador verde não aprova sozinho quando há decisão humana exigida.
