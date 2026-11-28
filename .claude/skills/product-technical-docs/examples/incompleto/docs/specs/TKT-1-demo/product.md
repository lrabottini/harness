# Cancelamento — TKT-1-demo

## Problema
Clientes cancelam pedidos pagos pelo atendimento, com retrabalho.

## Valor
O cliente cancela pelo aplicativo e o estorno começa no mesmo dia.

## O que muda
O cliente vê o botão de cancelamento. A decisão está em `pode_cancelar`.

## Como usar
O cliente abre o pedido e cancela. O estorno começa amanhã.

## Limitações
Pedidos com entrega parcial não podem ser cancelados. Débito técnico conhecido sem ticket.

## Flags
- `flag_inexistente`: liga o cancelamento.
- `novo_cancelamento`: liga o cancelamento para o cliente.
