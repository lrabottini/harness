# 02 · Especificação — PAG-231-cancelar-pedido
**Versão:** 1.0 · **Aprovado por (G1):** Gerente de Operações · **Modo:** completa

## 1. Contexto e objetivo
Reduzir a divergência de estoque causada por pedidos cancelados que não devolvem os itens. Métrica de sucesso: divergência de estoque por cancelamento igual a zero em 30 dias após a entrega.

## 2. Escopo e fora de escopo
**Dentro:** cancelamento de pedido pelo cliente e devolução dos itens ao estoque.
**Fora:** reembolso automático e cancelamento por operação interna.

## 3. Comportamentos por RF
### RF-001 · Cancelar pedido
- pre_condicoes: o pedido existe, pertence ao cliente autenticado e está em status PAGO ou AGUARDANDO_SEPARACAO.
- fluxo_principal: o cliente solicita o cancelamento, o sistema valida a janela de cancelamento, muda o status para CANCELADO e devolve os itens ao estoque.
- pos_condicoes: o pedido tem status CANCELADO e o saldo de cada item é aumentado pela quantidade cancelada.
- alternativas: pedido com status ENVIADO é recusado; pedido de outro cliente é recusado sem revelar sua existência.

### RF-002 · Avisar o cliente sobre o cancelamento
- pre_condicoes: o cancelamento de RF-001 foi concluído.
- fluxo_principal: o sistema registra a notificação e envia a mensagem de cancelamento ao canal escolhido pelo cliente.
- pos_condicoes: uma notificação de cancelamento existe para o pedido, com um único envio.
- alternativas: falha de envio mantém a notificação pendente para nova tentativa.

## 4. Regras de negócio
RN-001: pedido com status ENVIADO não pode ser cancelado. Pedido pago com boleto pode ser cancelado em até 24 horas após o envio. Dono da regra: Gerente de Operações.

## 5. Modelo canônico de contratos
### OP-001 · Cancelar pedido
- direcao: entrada do sistema, chamada pelo cliente.
- ator: cliente autenticado.
- autenticacao: sessão válida do cliente, com escopo de cancelamento de pedido.
- entradas: identificador do pedido, obrigatório, texto de até 20 caracteres.
- saidas: pedido com status CANCELADO e lista de itens devolvidos com quantidades.
- erros: PED-404: pedido não existe ou não pertence ao cliente, quando a consulta não encontra o pedido do cliente; PED-409: pedido não pode ser cancelado, quando o status é ENVIADO e a janela de 24 horas do boleto terminou.
- idempotencia: repetir o cancelamento de um pedido já CANCELADO devolve o mesmo resultado sem devolver o estoque de novo.
- efeitos: altera o status do pedido e aumenta o saldo dos itens.
- versao: 1, sem quebra de compatibilidade.
- exemplo: {"pedido": "P-100", "status": "CANCELADO", "itens": [{"item": "X-1", "quantidade": 2}]}

### MSG-001 · Pedido cancelado
- produtor: o sistema, ao concluir OP-001.
- consumidores: controle de estoque e serviço de notificação.
- momento_de_emissao: depois de o status CANCELADO ser gravado.
- conteudo: identificador do pedido, identificador do cliente (pseudônimo) e itens com quantidades.
- garantia_de_entrega: efetivamente uma vez, para o consumidor de estoque, por chave do pedido e status.
- ordenacao: por identificador do pedido.
- tratamento_de_falha: mensagem não processada vai para reprocessamento automático por até 3 tentativas e depois para fila de análise com alerta.
- evolucao: campos novos são opcionais e não alteram os existentes.
- exemplo: {"pedido": "P-100", "cliente": "C-881", "itens": [{"item": "X-1", "quantidade": 2}]}

## 6. Modelo de dados lógico
| Campo | Tipo | Restrição | Classe | Retenção |
|---|---|---|---|---|
| id_pedido | texto | obrigatório, único | público | 5 anos |
| id_cliente | texto | obrigatório | pessoal | 5 anos |
| status_pedido | enumeração | obrigatório | público | 5 anos |
| data_cancelamento | data e hora | opcional | pessoal | 5 anos |

## 7. Estados e transições
PAGO → CANCELADO (RF-001) · AGUARDANDO_SEPARACAO → CANCELADO (RF-001) · ENVIADO → sem transição de cancelamento.

## 8. Erros e casos de borda
Cancelamento repetido, cancelamento concorrente do mesmo pedido e pedido de outro cliente são tratados pelo contrato de OP-001.

## 9. Metas de RNF como SLI e SLO
- RNF-001: SLI é o percentil 95 do tempo de resposta de OP-001; SLO é p95 ≤ 800 ms, por janela de 30 dias, com carga de 200 requisições por segundo.
- RNF-002: SLI é a proporção de MSG-001 entregues ao consumidor de estoque; SLO é 99,9% em até 60 segundos, por janela de 30 dias.

## 10. Autorização (papel × ação)
| Papel | Cancelar pedido próprio | Cancelar pedido de outro |
|---|---|---|
| Cliente | sim | não (PED-404) |
| Operação | sim | sim |

## 11. Rollout e rollback
Liberação por flag para 10% dos clientes. Rollback desliga a flag; pedidos já cancelados permanecem cancelados e não são reabertos.

## 12. Critérios de aceite
- RF-001: Dado o pedido P-100 com status PAGO e 2 unidades do item X-1, Quando o cliente cancela, Então o status é CANCELADO e o saldo de X-1 aumenta em 2.
- RF-002: Dado o cancelamento de P-100 concluído, Quando o serviço de notificação processa MSG-001, Então existe exatamente uma notificação para P-100.

## 13. Decisões deixadas à arquitetura
| DA | Assunto | RNF que deve atender | Restrição (RC-xxx) | Status |
|---|---|---|---|---|
| DA-001 | Mecanismo de envio assíncrono da notificação | RNF-002 | | pendente |
| DA-002 | Forma de garantir a entrega efetiva de MSG-001 | RNF-002 | | pendente |

## 14. Rastreabilidade
RF-001 → RN-001 → OP-001 → CEN-001, CEN-002
RF-002 → RN-001 → MSG-001 → CEN-003
RNF-001 → OP-001 → CEN-004
RNF-002 → MSG-001 → CEN-005

## 15. Questões abertas
Nenhuma. Dono da confirmação de DA-001 e DA-002: arquiteto responsável, prazo na fase G2.
