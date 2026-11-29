# Ações e verificação

Postmortem sem ação é um relato. O valor está no que muda depois.

## Tipos de ação
| Tipo | Objetivo | Exemplo |
|---|---|---|
| prevenir | Impedir que a causa volte a existir | Validação que recusa o valor inválido; regra de verificador; teste de regressão |
| detectar | Perceber mais cedo e com menos esforço | Alerta de campo pessoal em log |
| mitigar | Reduzir o impacto quando acontecer de novo | Kill switch, modo degradado, runbook melhor |

SEV1 e SEV2 exigem pelo menos uma ação de prevenir: só detectar e mitigar deixa a causa dentro do sistema.

## Ação boa
- **Específica e verificável:** "exigir as cópias do campo pessoal no `spec_check`" e não "melhorar a spec".
- **Com dono e prazo:** o dono é um papel; o prazo é uma data. Sem os dois a ação não acontece, e o verificador bloqueia.
- **Poucas e importantes:** muitas ações diluem; priorize as que mais reduzem o risco.
- **Ligada ao sistema de trabalho:** vira ticket, e quando a causa escapou de uma fase do harness, vira FAL e ACAO na skill dessa fase.

## Verificação de eficácia
Ação feita não prova melhoria. Confirme com um teste que falharia antes da correção, uma simulação (game day) ou a ausência de reincidência por um período combinado. Ação vencida e não feita aparece como pendência no `incident_check.py`.

## Retroalimentação
O campo `origem` aponta a fase onde o problema deveria ter sido barrado, e o campo `fal` liga o incidente à falha registrada. É assim que incidente de produção vira regra nas fases anteriores (ver `docs/guardrails/retroalimentacao.md`).
