# 01 · Requisitos — PAG-231-cancelar-pedido
**Solicitante:** Operações · **Data:** 2026-11-27 · **Status:** confirmado

## Contexto e objetivo
Clientes cancelam pedidos e o estoque não é devolvido, gerando ruptura falsa e reclamações. Meta: zerar a divergência de estoque causada por cancelamento até o fim do próximo trimestre.

## Fontes
| ID | Tipo | Referência | Data | Autor/participantes (papéis) | Confiabilidade | Notas |
|---|---|---|---|---|---|---|
| SRC-01 | itsm | PAG-231 | 2026-11-20 | solicitante: Operações | média | descrição e 6 comentários |
| SRC-02 | codigo | src/orders/cancel.ts:42 | 2026-11-27 | repositório (commit a1b2c3d) | média | comportamento atual |
| SRC-03 | video | transcricao-reuniao-2026-11-24.vtt | 2026-11-24 | Operações, Logística, Produto | baixa | transcrição automática |
| SRC-04 | resposta | PAG-231#resposta-gerente | 2026-11-28 | Gerente de Operações | alta | resposta escrita sobre a janela do boleto |

## Partes interessadas
| Papel | Interesse | Poder | Responde por |
|---|---|---|---|
| Gerente de Operações | Reduzir reclamações e divergência | alto | produto, escopo, regras de negócio |
| Líder de Logística | Estoque correto após cancelamento | médio | regras de expedição |

## Escopo
**Dentro:** cancelamento de pedido pelo cliente e devolução dos itens ao estoque.
**Fora:** reembolso automático; cancelamento pela operação; alteração de pedido.
**Futuro:** reembolso automático, avaliado após o trimestre.

## Requisitos
### RF-001 · Cancelar pedido
- tipo: RF
- prioridade: Must
- descricao: Quando o cliente cancela um pedido cancelável, o sistema deve mudar o status para CANCELADO e devolver os itens ao estoque.
- ator: Cliente
- gatilho: O cliente solicita o cancelamento na área de pedidos.
- resultado: Pedido CANCELADO e estoque atualizado no mesmo ciclo.
- criterio_aceite: Dado um pedido PAGO do próprio cliente, Quando o cliente cancela, Então o status fica CANCELADO e o estoque de cada item aumenta pela quantidade pedida.
- erros_e_bordas: pedido de outro cliente recebe recusa sem alteração; pedido já cancelado recebe a mesma resposta sem novo estorno.
- permissao: somente o cliente dono do pedido.
- origem: SRC-01 (PAG-231#descricao); SRC-02 (src/orders/cancel.ts:42)
- confianca: confirmado
- dados_pessoais: id do cliente (pessoal, finalidade: vincular o pedido ao titular)
- status: confirmado

### RF-002 · Notificar o cliente
- tipo: RF
- prioridade: Should
- descricao: Quando o cancelamento for concluído, o sistema deve enviar ao cliente uma confirmação por e-mail em até 5 minutos.
- ator: Sistema
- gatilho: Cancelamento concluído com sucesso.
- resultado: Cliente recebe o e-mail de confirmação.
- criterio_aceite: Dado um cancelamento concluído, Quando o provedor de e-mail responde, Então o e-mail é enviado em até 5 minutos e o envio fica registrado.
- erros_e_bordas: falha do provedor gera nova tentativa e alerta para a operação, sem reverter o cancelamento.
- permissao: sistema, com o e-mail do cliente sem exposição a outros clientes.
- origem: SRC-03 (00:08:10); SRC-04
- confianca: confirmado
- dados_pessoais: e-mail do cliente (pessoal, finalidade: confirmação do cancelamento)
- status: confirmado

### RNF-001 · Tempo de resposta do cancelamento
- tipo: RNF
- prioridade: Must
- descricao: A operação de cancelamento deve responder dentro do limite medido.
- categoria: desempenho
- metrica: p95 de 800 ms, por 1000 requisições por minuto
- condicao_medicao: medido em paridade, com dados sintéticos, janela de 10 minutos, após aquecimento
- criterio_aceite: Dado a carga de 1000 requisições por minuto, Quando a medição roda por 10 minutos, Então o p95 fica abaixo de 800 ms.
- origem: SRC-01
- confianca: confirmado

### RN-001 · Janela de cancelamento
- tipo: RN
- prioridade: Must
- descricao: Pedido enviado não pode ser cancelado, exceto pedido pago com boleto, que pode ser cancelado até 24 horas depois do envio.
- regra: status ENVIADO bloqueia o cancelamento; boleto com envio há até 24 horas permite o cancelamento
- dono_regra: Gerente de Operações
- excecoes: pedido com entrega parcial não entra nesta regra e segue o processo manual
- criterio_aceite: Dado um pedido ENVIADO com boleto, Quando o cliente cancela 10 horas depois do envio, Então o cancelamento é aceito; Dado o mesmo pedido, Quando cancela 25 horas depois, Então a operação é recusada.
- origem: SRC-02 (src/orders/cancel.ts:42); SRC-04 (resposta escrita)
- confianca: confirmado

### RNF-002 · Segurança da autorização
- tipo: RNF
- prioridade: Must
- descricao: A verificação de dono do pedido deve ocorrer no servidor, em toda chamada de cancelamento.
- categoria: segurança
- metrica: 100% das chamadas de cancelamento com verificação de dono, sem exceção
- condicao_medicao: teste de abuso com pedido de outro cliente, em cada ambiente de teste
- criterio_aceite: Dado um pedido de outro cliente, Quando a chamada de cancelamento é feita, Então a resposta é recusa e o pedido não muda.
- origem: SRC-01 (PAG-231#seguranca)
- confianca: confirmado

### RNF-003 · Privacidade do dado pessoal
- tipo: RNF
- prioridade: Must
- descricao: O e-mail e o identificador do cliente não devem aparecer em logs do cancelamento, e o dado deve ser eliminado após o prazo de retenção.
- categoria: privacidade
- metrica: 0 ocorrências do e-mail ou do identificador em logs; retenção de 2 anos para o e-mail
- condicao_medicao: busca nos logs de homologação após execução de cem cancelamentos sintéticos; rotina de eliminação executada em ambiente de teste
- criterio_aceite: Dado cem cancelamentos sintéticos, Quando os logs são pesquisados, Então nenhum e-mail ou identificador de cliente aparece.
- origem: SRC-02; SRC-04
- confianca: confirmado

### RNF-004 · Disponibilidade do cancelamento
- tipo: RNF
- prioridade: Should
- descricao: A operação de cancelamento deve estar disponível na maior parte do tempo.
- categoria: disponibilidade
- metrica: disponibilidade mensal de 99,9%
- condicao_medicao: medida pela razão entre requisições com resposta válida e total, em janela mensal
- criterio_aceite: Dado um mês de operação, Quando a disponibilidade é calculada, Então ela é igual ou superior a 99,9%.
- origem: SRC-01
- confianca: confirmado

### RNF-005 · Observabilidade do cancelamento
- tipo: RNF
- prioridade: Should
- descricao: Cada cancelamento deve gerar um registro de auditoria com o resultado e o motivo de recusa, quando houver.
- categoria: observabilidade
- metrica: 100% dos cancelamentos com registro de resultado
- condicao_medicao: contagem de registros de auditoria frente ao total de cancelamentos em ambiente de teste
- criterio_aceite: Dado um cancelamento recusado, Quando a auditoria é consultada, Então o registro mostra a recusa e o motivo.
- origem: SRC-01
- confianca: confirmado

## Conflitos entre fontes
| ID | Tema | Fonte A | Versão A | Fonte B | Versão B | Status | Decisor |
|---|---|---|---|---|---|---|---|
| CONF-01 | Cancelar pedido enviado | SRC-02 | código bloqueia todo pedido ENVIADO | SRC-03 | aceita até 24h para boleto (ouvido, 00:12:31) | resolvido | Gerente de Operações (SRC-04) |

## Qualidades não aplicáveis
- acessibilidade: sem interface nova; o cancelamento usa a tela existente, já coberta pelo padrão da empresa.
- portabilidade: sem nova plataforma; roda no serviço atual.
