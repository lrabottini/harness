# 04 · Cenários de Teste — PAG-231-cancelar-pedido (rascunho)

### CEN-001 · cancelamento de pedido pago
- origem: RF-001, RN-001
- tecnica: tabela-decisao
- nivel: unitario
- categoria: positivo
- prioridade: P1
- dado: pedido P-100 com status PAGO e 2 unidades de X-1
- quando: o cliente cancela P-100
- entao: o cancelamento funciona corretamente
- massa: pedido P-100

### CEN-003 · pedido de outro cliente
- origem: OP-001
- tecnica: erro-condicao
- nivel: integracao
- categoria: negativo
- prioridade: P1
- dado: pedido P-200 de outro cliente
- quando: o cliente chama OP-001 com P-200
- entao: resposta PED-404
- massa: cliente joao.silva@example.com e pedido P-200

### CEN-006 · limite do identificador
- origem: OP-001
- tecnica: valor-limite
- nivel: unitario
- categoria: borda
- prioridade: P2
- dado: identificador com 21 caracteres
- quando: OP-001 é chamada
- entao: rejeitado com 400
- massa: identificador sintético

### CEN-008 · transição proibida
- origem: ESTADO-ENVIADO, RN-001
- tecnica: transicao-estado
- nivel: unitario
- categoria: negativo
- prioridade: P1
- dado: pedido P-101 com status ENVIADO
- quando: ENVIADO → CANCELADO é solicitada
- entao: recusada com PED-409
- massa: pedido P-101

### CEN-018 · cancelamento pela tela com notificação
- origem: RF-001, RF-002
- tecnica: fluxo
- nivel: e2e
- categoria: positivo
- prioridade: P1
- dado: cliente C-881 com pedido P-100 pago
- quando: o cliente cancela pela tela
- entao: tela exibe CANCELADO e uma notificação é registrada
- massa: cliente C-881 sintético

### CEN-022 · jornada de estorno
- origem: RF-001
- tecnica: fluxo
- nivel: e2e
- categoria: positivo
- prioridade: P2
- dado: pedido P-103 pago com cartão
- quando: o cancelamento é concluído
- entao: estorno é emitido com valor 150,00
- massa: pedido P-103

### CEN-023 · jornada de cancelamento completa
- origem: RF-001
- tecnica: fluxo
- nivel: e2e
- categoria: positivo
- prioridade: P2
- dado: cliente C-882 com pedido P-104
- quando: o cliente cancela pelo aplicativo e depois pelo site
- entao: o status CANCELADO aparece nos dois canais com o valor 2 de saldo
- massa: cliente C-882 sintético
