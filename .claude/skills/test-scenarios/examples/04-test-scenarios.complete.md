# 04 · Cenários de Teste — PAG-231-cancelar-pedido
**Baseado em:** 02-spec.md (v1.0, aprovado no G1) · **Técnicas:** ver references/tecnicas-de-projeto.md · **Ciclo:** ATDD (aceitação) e TDD (unitário), ver references/atdd-tdd-bdd.md

## 1. Cenários de aceitação (ATDD / BDD)

### CEN-001 · cancelamento de pedido pago
- origem: RF-001, RN-001
- tecnica: tabela-decisao
- nivel: unitario
- categoria: positivo
- prioridade: P1
- risco: 9
- dado: pedido P-100 com status PAGO, 2 unidades do item X-1 e saldo de X-1 igual a 5
- quando: o cliente C-881 cancela P-100
- entao: status do pedido é CANCELADO e saldo de X-1 passa a 7
- massa: pedido P-100, item X-1 e cliente C-881 (factories sintéticas)

### CEN-002 · recusa de cancelamento com boleto fora da janela
- origem: RF-001, RN-001
- tecnica: tabela-decisao
- nivel: unitario
- categoria: negativo
- prioridade: P1
- risco: 9
- dado: pedido P-101 com status ENVIADO, pagamento por boleto e envio há 25 horas
- quando: o cliente cancela P-101
- entao: resposta PED-409 e status do pedido permanece ENVIADO
- massa: pedido P-101 com data de envio injetada no relógio do teste

### CEN-003 · pedido de outro cliente é recusado sem revelar existência
- origem: OP-001
- tecnica: erro-condicao
- nivel: integracao
- categoria: negativo
- prioridade: P1
- risco: 9
- dado: pedido P-200 pertence ao cliente C-900 e a sessão autenticada é do cliente C-881
- quando: C-881 chama OP-001 com o identificador P-200
- entao: resposta PED-404, igual à resposta para um pedido inexistente P-999
- massa: pedidos P-200 e P-999, clientes C-881 e C-900

### CEN-004 · cancelamento de pedido enviado fora da janela
- origem: OP-001, RN-001
- tecnica: erro-condicao
- nivel: integracao
- categoria: negativo
- prioridade: P1
- risco: 9
- dado: pedido P-101 com status ENVIADO e boleto fora da janela de 24 horas
- quando: o cliente chama OP-001 com P-101
- entao: resposta PED-409, status ENVIADO inalterado e saldo de X-1 inalterado
- massa: pedido P-101

### CEN-005 · repetição do cancelamento não devolve estoque de novo
- origem: OP-001
- tecnica: duplicidade
- nivel: integracao
- categoria: borda
- prioridade: P1
- risco: 9
- dado: pedido P-100 já cancelado e saldo de X-1 igual a 7
- quando: o cliente chama OP-001 com P-100 pela segunda vez
- entao: resposta com status CANCELADO e saldo de X-1 continua 7
- massa: pedido P-100 cancelado

### CEN-006 · limite do identificador de pedido
- origem: OP-001
- tecnica: valor-limite
- nivel: unitario
- categoria: borda
- prioridade: P2
- risco: 4
- dado: identificador de pedido com 20 caracteres e identificador com 21 caracteres
- quando: a validação de entrada de OP-001 é executada para cada um
- entao: 20 caracteres são aceitos e 21 caracteres são rejeitados com resposta 400
- massa: identificadores sintéticos nos limites

### CEN-007 · dois cancelamentos simultâneos do mesmo pedido
- origem: OP-001, RN-001
- tecnica: concorrencia
- nivel: integracao
- categoria: concorrencia
- prioridade: P1
- risco: 6
- dado: pedido P-100 com status PAGO e 2 unidades de X-1
- quando: duas requisições de cancelamento de P-100 chegam no mesmo instante
- entao: exatamente uma transição para CANCELADO ocorre e o saldo de X-1 aumenta em 2 uma única vez
- massa: pedido P-100 e duas requisições concorrentes

### CEN-008 · transição proibida de ENVIADO para CANCELADO
- origem: ESTADO-ENVIADO, RN-001
- tecnica: transicao-estado
- nivel: unitario
- categoria: negativo
- prioridade: P1
- risco: 9
- dado: pedido P-101 com status ENVIADO
- quando: ENVIADO → CANCELADO é solicitada por qualquer papel
- entao: a transição é recusada com PED-409 e o status permanece ENVIADO
- massa: pedido P-101

### CEN-009 · transição de PAGO para CANCELADO
- origem: ESTADO-PAGO, RF-001
- tecnica: transicao-estado
- nivel: unitario
- categoria: positivo
- prioridade: P2
- risco: 4
- dado: pedido P-100 com status PAGO
- quando: o cliente cancela P-100
- entao: status muda de PAGO para CANCELADO
- massa: pedido P-100

### CEN-010 · transição de AGUARDANDO_SEPARACAO para CANCELADO
- origem: ESTADO-AGUARDANDO_SEPARACAO, RF-001
- tecnica: transicao-estado
- nivel: unitario
- categoria: positivo
- prioridade: P2
- risco: 4
- dado: pedido P-102 com status AGUARDANDO_SEPARACAO
- quando: o cliente cancela P-102
- entao: status muda de AGUARDANDO_SEPARACAO para CANCELADO
- massa: pedido P-102

### CEN-011 · mensagem repetida não duplica o efeito no estoque
- origem: MSG-001
- tecnica: duplicidade
- nivel: integracao
- categoria: borda
- prioridade: P1
- risco: 9
- dado: o consumidor de estoque já processou MSG-001 do pedido P-100 e saldo de X-1 é 7
- quando: a mesma MSG-001 é entregue novamente
- entao: saldo de X-1 continua 7 e nenhuma nova alteração é gravada
- massa: mensagem MSG-001 sintética do pedido P-100

### CEN-012 · falha repetida do consumidor de notificação
- origem: MSG-001
- tecnica: falha-dependencia
- nivel: integracao
- categoria: falha
- prioridade: P1
- risco: 6
- dado: o consumidor de notificação falha 3 vezes seguidas ao processar MSG-001 do pedido P-100
- quando: o limite de 3 tentativas é atingido
- entao: a mensagem vai para a fila de análise e um alerta é emitido com o identificador P-100
- massa: falha simulada no consumidor (duble)

### CEN-013 · mensagens entregues fora de ordem
- origem: MSG-001
- tecnica: ordem
- nivel: integracao
- categoria: borda
- prioridade: P2
- risco: 4
- dado: mensagens do pedido P-100 chegam na ordem 2 e depois 1
- quando: o consumidor processa as duas
- entao: o status final do pedido P-100 é CANCELADO e a mensagem 2 só é aplicada depois da 1
- massa: duas mensagens sintéticas do pedido P-100

### CEN-014 · cliente não cancela pedido de outro cliente
- origem: AUT-Cliente, RF-001
- tecnica: abuso
- nivel: seguranca
- categoria: seguranca
- prioridade: P1
- risco: 9
- dado: cliente C-881 autenticado e pedido P-200 do cliente C-900
- quando: C-881 tenta cancelar P-200
- entao: resposta PED-404, saldo de estoque inalterado e pedido P-200 sem alteração
- massa: clientes C-881 e C-900 sintéticos

### CEN-015 · operação cancela pedido de qualquer cliente com auditoria
- origem: AUT-Operação, RF-001
- tecnica: tabela-decisao
- nivel: integracao
- categoria: autorizacao
- prioridade: P2
- risco: 6
- dado: usuário de operação autenticado e pedido P-200 do cliente C-900 com status PAGO
- quando: a operação cancela P-200
- entao: status muda para CANCELADO e o registro de auditoria contém o identificador do operador
- massa: usuário de operação sintético

### CEN-016 · latência de OP-001 sob carga de pico
- origem: RNF-001, OP-001
- tecnica: carga
- nivel: performance
- categoria: nfr
- prioridade: P1
- risco: 6
- dado: ambiente de paridade com 50 milhões de pedidos sintéticos e carga de 200 req/s por 20 minutos
- quando: OP-001 é chamada na carga
- entao: p95 ≤ 800 ms em 3 execuções e taxa de erro ≤ 1%
- massa: 50 milhões de pedidos sintéticos

### CEN-017 · entrega de notificações sob volume
- origem: RNF-002, MSG-001
- tecnica: carga
- nivel: performance
- categoria: nfr
- prioridade: P2
- risco: 4
- dado: 10 000 mensagens MSG-001 publicadas em 10 minutos com consumidor saudável
- quando: o consumidor de estoque processa as mensagens
- entao: 99,9% das mensagens são processadas em até 60 s e nenhuma mensagem confirmada é perdida
- massa: 10 000 mensagens sintéticas

### CEN-018 · cancelamento pela tela com notificação registrada
- origem: RF-001, RF-002
- tecnica: fluxo
- nivel: e2e
- categoria: positivo
- prioridade: P1
- risco: 6
- dado: cliente C-881 autenticado com pedido P-100 pago
- quando: o cliente cancela P-100 pela tela de pedidos
- entao: a tela exibe o status CANCELADO e exatamente uma notificação de cancelamento é registrada para P-100
- massa: cliente C-881 e pedido P-100 sintéticos

### CEN-019 · falha no envio mantém a notificação pendente
- origem: RF-002, MSG-001
- tecnica: falha-dependencia
- nivel: unitario
- categoria: falha
- prioridade: P2
- risco: 6
- dado: serviço de envio indisponível no momento do cancelamento de P-100
- quando: o serviço de notificação tenta enviar a mensagem
- entao: a notificação de P-100 permanece com status PENDENTE para nova tentativa
- massa: serviço de envio simulado (duble)

### CEN-020 · notificação enviada uma única vez
- origem: RF-002
- tecnica: fluxo
- nivel: integracao
- categoria: positivo
- prioridade: P2
- risco: 4
- dado: cancelamento de P-100 concluído
- quando: o serviço de notificação processa MSG-001
- entao: exatamente uma notificação existe para P-100 com status ENVIADA
- massa: pedido P-100 sintético

### CEN-021 · log de cancelamento sem identificador de cliente em claro
- origem: RN-001, OP-001
- tecnica: particao
- nivel: integracao
- categoria: lgpd
- prioridade: P1
- risco: 9
- dado: cancelamento do pedido P-100 do cliente C-881 em ambiente de teste, com campo id_cliente preenchido
- quando: o fluxo de cancelamento é executado
- entao: o valor C-881 não aparece em nenhuma linha de log e o log exibe o pseudônimo C-***
- massa: cliente C-881 sintético

### CEN-022 · retenção elimina a data de cancelamento após o prazo
- origem: RN-001
- tecnica: particao
- nivel: integracao
- categoria: lgpd
- prioridade: P2
- risco: 4
- dado: pedido P-100 cancelado há 5 anos e 1 dia com campo data_cancelamento preenchido
- quando: a rotina de retenção é executada
- entao: o campo data_cancelamento fica nulo e o status CANCELADO permanece
- massa: pedido P-100 com data ajustada no relógio do teste

### CEN-024 · invariante do saldo no cancelamento
- origem: RN-001, OP-001
- tecnica: propriedade
- nivel: unitario
- categoria: borda
- prioridade: P2
- risco: 6
- dado: 1000 pedidos pagos gerados com quantidades aleatórias entre 1 e 10 unidades por item
- quando: cada pedido é cancelado uma vez
- entao: para cada item o saldo final é igual ao saldo anterior mais a quantidade cancelada, em todos os 1000 casos
- massa: gerador de pedidos com seed fixa e registrada

## 2. Exploração (charter)

### CEN-023 · exploração de cancelamento perto da janela de 24 horas
- origem: RN-001, OP-001
- tecnica: exploratorio
- nivel: exploratorio
- categoria: borda
- prioridade: P3
- risco: 6
- dado: pedido P-101 com boleto próximo do limite de 24 horas
- quando: sessão exploratória de 60 minutos combina cancelamento, envio e troca de status
- entao: o estado final é CANCELADO ou ENVIADO, nunca os dois, e cada achado é registrado como novo cenário CEN-0xx
- massa: pedido P-101 e relógio controlado

## 3. Matriz de rastreabilidade
| RF | CEN | Nível | Teste | Status |
|---|---|---|---|---|
| RF-001 | CEN-001, CEN-002, CEN-009, CEN-010 | unitário | | pendente |
| RF-002 | CEN-018, CEN-019, CEN-020 | e2e, integração, unitário | | pendente |
| OP-001 | CEN-003, CEN-004, CEN-005, CEN-006, CEN-007, CEN-024 | integração, unitário | | pendente |
| MSG-001 | CEN-011, CEN-012, CEN-013 | integração | | pendente |
| RNF-001 | CEN-016 | performance | | pendente |
| RNF-002 | CEN-017 | performance | | pendente |
