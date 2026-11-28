# Registro de decisões do processo

Decisão sobre o fluxo também é decisão: aprovar um portão, voltar uma fase, aceitar um risco, abrir exceção, resolver uma divergência. Cada uma entra no registro com data, tipo, alvo, decisão, aprovador e motivo. Inspirado no formato de ADR (Michael Nygard): o contexto e a razão ficam junto da decisão, para quem chegar depois entender por quê.

## Tipos
| Tipo | Quando | Campos obrigatórios |
|---|---|---|
| aprovacao | Portão aprovado | aprovador de papel real, motivo |
| retorno | Fase volta | motivo, fase de destino |
| risco-aceito | Risco residual aceito | dono, prazo, reavaliação (em riscos.md) |
| divergencia | Conflito entre papéis | escalado a, resolução, status |
| excecao | Portão pulado ou regra contornada | motivo, quem autorizou, prazo para regularizar |

## Regras
- Escreva a decisão no momento, não depois.
- Motivo é a razão, não o nome da pessoa.
- Decisão revertida gera nova entrada; a antiga não é apagada.
