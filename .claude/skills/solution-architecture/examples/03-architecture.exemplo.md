# 03 · Arquitetura — feat2
**Aprovado por (G2):** pendente

## Contexto do projeto
Inventário: 03-stack-context.md.

## Direcionadores
### Princípios
- P1: dado pessoal só em serviço com classe declarada.

## Adequação a RNF
| RNF | QAS | Componentes | Veredito | Plano e evidência | ADR |
|---|---|---|---|---|---|
| RNF-001 | QAS-001 | SQL Server, serviço de pedidos | ajustar: índice e consulta de OP-001 (CAP-001); dono: time de pedidos; prazo: 2026-12-15 | ajuste de índice | |
| RNF-002 | QAS-002 | serviço de notificação | trocar: fila por ADR-003 com prova PERF-001 | PERF-001 | ADR-003 |

## Premissas
| PRE | Premissa | Verificação | Status |
|---|---|---|---|
| PRE-001 | tabela de pedidos cabe em um nó | medição em paridade (PERF-001) | confirmada |

## Modelo de capacidade
### CAP-001 · latência de OP-001
Taxa 200 req/s, serviço 150 ms, 8 núcleos, utilização 0,7, serial 0,1. Ferramenta capacity_model.py. Concorrência 30; 6 nós.

## Decisões
| DA | Decisão | Status | ADR |
|---|---|---|---|
| DA-001 | notificação assíncrona | decidido | ADR-002 |
| DA-002 | entrega efetiva de MSG-001 | decidido | ADR-003 |

## Padrões adotados
- Database per Service · QAS-001 · ABB: serviço de pedidos · SBB: banco do serviço · custo: integração por evento.
- Transactional outbox · QAS-002 · ABB: publicação de eventos · SBB: tabela de outbox e publicador · custo: tabela extra.

## Contrato: formato por família
| Família | OP ou MSG | Formato | Justificativa | Verificação |
|---|---|---|---|---|
| síncrona | OP-001 | OpenAPI 3.1 | padrão já usado no projeto | Spectral |
| evento | MSG-001 | AsyncAPI com JSON Schema | mensagem entre times | validação do schema |

## Visão de contexto e contêineres (C4 níveis 1 e 2)
Contexto e contêineres descritos no diagrama da feature.

## Visão de componentes (C4 nível 3)
Serviço de pedidos, publicador de eventos e consumidor de estoque.

## Visão de implantação
Escala declarada em CAP-001.

## Dados e consistência
OP-001 usa transação local com isolamento snapshot. MSG-001 sai pela outbox na mesma transação. Consumidor idempotente por chave do pedido.

## Otimizações dentro da stack atual
Índice em status_pedido, pool de conexões dimensionado em CAP-001.

## Segurança
Autenticação OIDC por sessão. Autorização por papel conforme spec.

## Privacidade
id_cliente é pessoal; cópias no estoque usam apenas o pedido.

## Observabilidade
RED por operação e trace distribuído; SLO da spec.

## Operação
Deploy por flag; rollback desliga a flag.

## Testabilidade
Contrato validado no CI.

## Regras arquiteturais
| FF | Regra | Origem | Teste |
|---|---|---|---|
| FF-001 | serviço não acessa banco de outro serviço | ADR-002 | tests/architecture/FF-001_banco_por_servico.test.ts |

## Riscos arquiteturais
| R | Descrição | Probabilidade | Impacto | RNF afetado | Dono | Plano |
|---|---|---|---|---|---|---|
| R-001 | pico de cancelamentos | média | médio | RNF-001 | time de pedidos | teste de carga em 2026-12-01 |

## Plano em fatias verticais e migração
Fatia 1: cancelamento. Fatia 2: notificação.

## Dependências novas
Nenhuma.

## Questões abertas
Nenhuma.
