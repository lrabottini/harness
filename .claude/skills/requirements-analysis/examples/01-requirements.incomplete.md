# 01 · Requisitos — PAG-231-cancelar-pedido
**Solicitante:** Operações · **Data:** 2026-11-27 · **Status:** rascunho

## Contexto e objetivo
Clientes cancelam pedidos e o estoque não é devolvido, gerando ruptura falsa e reclamações. Meta: zerar divergência de estoque causada por cancelamento.

## Fontes
| ID | Tipo | Referência | Data | Autor/participantes (papéis) | Confiabilidade | Notas |
|---|---|---|---|---|---|---|
| SRC-01 | itsm | PAG-231 | 2026-11-20 | solicitante: Operações | média | descrição e 6 comentários |
| SRC-02 | codigo | src/orders/cancel.ts:42 | 2026-11-27 | repositório (commit a1b2c3d) | média | comportamento atual |
| SRC-03 | video | transcricao-reuniao-2026-11-24.vtt | 2026-11-24 | Operações, Logística, Produto | baixa | transcrição automática |

## Partes interessadas
| Papel | Interesse | Poder | Responde por |
|---|---|---|---|
| Gerente de Operações | Reduzir reclamações | alto | produto, escopo, regras de negócio |
| Líder de Logística | Estoque correto | médio | regras de expedição |

## Escopo
**Dentro:** cancelamento de pedido pelo cliente e devolução do item ao estoque.
**Fora:**
**Futuro:** reembolso automático.

## Requisitos
### RF-001 · Cancelar pedido
- tipo: RF
- prioridade: Must
- descricao: Quando o cliente cancela um pedido cancelável, o sistema deve mudar o status para CANCELADO e devolver os itens ao estoque.
- ator: Cliente
- gatilho: O cliente solicita o cancelamento na área de pedidos.
- resultado: Pedido CANCELADO e estoque atualizado.
- criterio_aceite: Cliente cancela e o estoque volta.
- origem: SRC-01 (PAG-231#descricao); SRC-02 (src/orders/cancel.ts:42)
- confianca: inferido
- dados_pessoais: nenhum
- status: rascunho

### RF-002 · Notificar o cliente
- tipo: RF
- prioridade: Should
- descricao: O sistema deve avisar o cliente rapidamente por e-mail quando o cancelamento for concluído, usando uma fila Kafka.
- ator: Sistema
- gatilho: Cancelamento concluído.
- resultado: Cliente recebe o aviso.
- origem: SRC-03 (00:08:10)
- confianca: hipotese
- dados_pessoais: nenhum
- status: rascunho

### RNF-001 · Tempo de resposta do cancelamento
- tipo: RNF
- prioridade: Must
- descricao: O cancelamento deve ser rápido.
- categoria: desempenho
- metrica: rápido
- origem: SRC-01
- confianca: inferido

### RN-001 · Janela de cancelamento
- tipo: RN
- prioridade: Must
- descricao: Pedido enviado não pode ser cancelado, exceto boleto em até 24h.
- regra: status ENVIADO → bloqueia; boleto → até 24h
- criterio_aceite: Dado pedido ENVIADO com boleto, Quando o cliente cancela em 10h, Então o cancelamento é aceito.
- origem: SRC-02 (src/orders/cancel.ts:42); SRC-03 (00:12:31)
- confianca: hipotese

## Conflitos entre fontes
| ID | Tema | Fonte A | Versão A | Fonte B | Versão B | Status | Decisor |
|---|---|---|---|---|---|---|---|
| CONF-01 | Cancelar pedido enviado | SRC-02 | código bloqueia todo pedido ENVIADO | SRC-03 | aceita até 24h para boleto (ouvido, 00:12:31) | aberto | Gerente de Operações |

## Qualidades não aplicáveis
- acessibilidade: sem interface nova; cancelamento usa a tela existente.
