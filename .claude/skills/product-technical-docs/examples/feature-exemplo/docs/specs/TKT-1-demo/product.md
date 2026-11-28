# Cancelamento de pedido pago — TKT-1-demo

## Problema
Clientes cancelavam pedidos pagos pelo atendimento, com retrabalho da operação e atraso no estorno.

## Valor
O cliente cancela o próprio pedido pago pelo aplicativo, e o estorno é iniciado no mesmo dia.

## O que muda
O cliente vê o botão de cancelamento em pedidos pagos. A regra de decisão está em `pode_cancelar`, e a chamada passa por `cancelar`.

## Como usar
O cliente abre o pedido, toca em cancelar e confirma. Pedidos enviados com boleto podem ser cancelados por 24 horas depois do envio.

## Limitações
Pedidos com entrega parcial não podem ser cancelados por esta versão. Débito conhecido: TKT-22, validação de cupom no cancelamento.

## Flags
- `novo_cancelamento`: liga o cancelamento para o cliente. Desligada por padrão em produção.

## Impacto e migração
Sem migração de dados. Desligar a flag restaura o comportamento anterior imediatamente. Clientes com pedido em aberto não são afetados.
