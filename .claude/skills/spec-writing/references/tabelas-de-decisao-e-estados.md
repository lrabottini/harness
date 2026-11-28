# Tabelas de decisão e de estados

Regra com muitas combinações de condições fica ilegível em prosa. Duas formas tornam a regra completa e verificável.

## Tabela de decisão (DMN, OMG)
Condições em colunas, regras em linhas, resultado na última coluna. Cada combinação possível aparece, e a ausência de uma combinação é um defeito a resolver.

| Status | Boleto | Horas desde o envio | Resultado |
|---|---|---|---|
| PAGO | — | — | cancelável |
| ENVIADO | sim | ≤ 24 | cancelável |
| ENVIADO | sim | > 24 | recusado (PED-409) |
| ENVIADO | não | — | recusado (PED-409) |

## Tabela de estados e transições
Estados em linhas, eventos em colunas, transição ou "proibido" em cada célula. Combinação proibida explícita evita transição implícita.

| De \ Evento | cancelar | enviar | pagar |
|---|---|---|---|
| PAGO | CANCELADO | ENVIADO | — |
| ENVIADO | proibido | — | — |
| CANCELADO | proibido | proibido | proibido |

## Regra do harness
Regra com mais de duas condições usa tabela. A tabela de decisão é a fonte; o texto explica. Os cenários de teste cobrem cada linha, e o `scenarios_check.py` confere a cobertura das transições válidas e proibidas.
