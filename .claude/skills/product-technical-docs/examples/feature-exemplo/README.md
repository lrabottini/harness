# Pedidos

Serviço de pedidos. Cancelamento de pedido pago está atrás da flag `novo_cancelamento`.

## Como rodar
1. Copie `.env.example` para `.env` e preencha os valores no secret manager ou no ambiente.
2. Execute `python -m pedidos` (exemplo de comando).

## Variáveis de ambiente
| Nome | Propósito | Formato | Segredo |
|---|---|---|---|
| PEDIDOS_DB_URL | conexão com o banco de pedidos | URL | sim |
| PEDIDOS_TIMEOUT_MS | tempo limite de chamadas externas | inteiro em milissegundos | não |

Documentação técnica: `docs/tech/cancelamento.md`.
