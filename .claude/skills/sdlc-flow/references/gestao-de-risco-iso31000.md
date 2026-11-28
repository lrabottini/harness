# Gestão de risco (ISO 31000)

A ISO 31000 descreve o processo de gestão de risco: identificar, analisar, avaliar, tratar, monitorar e comunicar. No fluxo, o risco residual é o que sobra depois das correções e precisa de dono.

## Tratamento
| Opção | Quando |
|---|---|
| Evitar | O risco é inaceitável e a mudança pode ser descartada |
| Reduzir | Há controle viável (teste, flag, rollback) |
| Transferir | Contrato ou seguro, quando faz sentido |
| Aceitar | Risco residual dentro do apetite, com dono, prazo e reavaliação |

## Risco aceito no harness
Registrado em `riscos.md` com `dono`, `prazo` e `reavaliação`. O flow_check.py bloqueia: risco sem dono, sem prazo ou vencido. Risco aceito não é esquecido: é reavaliado.

## Apetite
Definido pela empresa. Risco que ultrapassa o apetite não pode ser aceito pelo time; sobe ao dono do risco.
