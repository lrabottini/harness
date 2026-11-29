# 02 · Especificação — PAG-231-cancelar-pedido
**Versão:** 0.3 · **Modo:** delta

## 1. Contexto e objetivo
Reduzir divergência de estoque causada por cancelamentos.

## 2. Escopo
**Dentro:** cancelamento pelo cliente. **Fora:** reembolso.

## 3. Comportamentos por RF
### RF-001 · Cancelar pedido
- pre_condicoes: pedido existe e pertence ao cliente autenticado.
- fluxo_principal: o cliente cancela e o sistema deve publicar o evento no Kafka rápido.

### RF-002 · Avisar o cliente
- fluxo_principal: o sistema envia um aviso.
- pos_condicoes: cliente avisado.

## 4. Regras de negócio
RN-001: pedido enviado não pode ser cancelado; boleto aceita até 24 h. O sistema deve bloquear. Dono: Gerente de Operações.

## 5. Modelo canônico de contratos
### OP-001 · Cancelar pedido
- direcao: entrada
- ator: cliente
- autenticacao: token do cliente
- entradas: id do pedido
- saidas: pedido com status CANCELADO
- erros: PED-409: pedido já enviado
- efeitos: altera status e estoque
- exemplo: {"pedido": "P-100"}

### MSG-001 · Pedido cancelado
- produtor: pedido cancelado
- consumidores: estoque e notificação
- conteudo: id do pedido, cliente e itens
- garantia_de_entrega: pelo menos uma vez

## 6. Modelo de dados lógico
| Campo | Tipo | Restrição | Classe | Retenção |
|---|---|---|---|---|
| id_pedido | texto | obrigatório | | 5 anos |
| email_cliente | texto | obrigatório | pessoal | 5 anos |
| data_cancelamento | data | opcional | | 5 anos |

## 7. Metas de RNF como SLI e SLO
- RNF-001: latência de cancelamento rápida.

## 8. Autorização
Cliente cancela apenas seus pedidos. Funcionário de operação cancela qualquer pedido.

## 9. Critérios de aceite
- RF-001: cliente cancela pedido P-100 e o estoque volta.
- RF-002 aviso enviado.

## 10. Decisões deixadas à arquitetura
| DA | Assunto | RNF | Restrição | Status |
|---|---|---|---|---|
| DA-001 | notificação assíncrona | RNF-001 | | pendente |
| DA-002 | protocolo de integração | | | pendente |

## 11. Rastreabilidade
RF-001 → RN-001 → OP-001 → CEN-001

## 12. Contato
Testes com cliente joao.silva@example.com, pedido P-100.
