# 03 · Arquitetura de Solução — <ticket>-<slug>
**Aprovado por (G2):** · **Handoff:** `check_handoff.py` executado em · **Versão:** · **Data:**

Estrutura: visões C4 (contexto, contêineres, componentes), com as seções de atributos de qualidade e de operação. Termos de referência: TOGAF ADM (ABB e SBB) e padrões de microsserviços de Chris Richardson.

## Contexto do projeto
Inventário: `03-stack-context.md` (gerado por `scan_stack.py`).
Lacunas respondidas pelo time (ver `templates/prod-context-form.md` para dados de produção):

## Direcionadores
### Princípios de arquitetura
- P1:
- P2:
- P3:

## Adequação a RNF
| RNF | QAS | Componentes envolvidos | Veredito | Plano e evidência | ADR |
|---|---|---|---|---|---|
| RNF-001 | QAS-001 | | atende · ajustar · trocar · sem medição | (trocar: PERF-xxx; ajustar: dono e prazo AAAA-MM-DD) | |
<!-- Cenários de qualidade: references/quality-scenarios.md -->

## Premissas
<!-- Tudo que a arquitetura assume e que pode deixar de valer. Cada premissa tem ID e plano de verificação.
     Status: confirmada | refutada | nao verificada. Revisada ao fim de cada fatia (feature-development). -->
| PRE | Premissa | Verificação (medição, teste, fonte) | Status |
|---|---|---|---|
| PRE-001 | | | nao verificada |

## Modelo de capacidade
### CAP-001 · <RNF ou QAS>
Premissas: taxa de pico, tempo de serviço, núcleos por nó, utilização alvo, fração serial.
Resultado: concorrência (Little), nós necessários, ganho máximo (Amdahl). Ferramenta: `capacity_model.py`.

## Decisões
| DA | Decisão | Status | ADR |
|---|---|---|---|
| DA-001 | | decidido · pendente | ADR-001 |

## Padrões adotados
<!-- Uma linha por padrão. Cada linha cita o QAS que o motiva. Richardson: references/architecture-patterns.md -->
- <padrão> · QAS-xxx · ABB: <componente lógico> · SBB: <implementação> · custo aceito:

## Contrato: formato por família
| Família | OP ou MSG | Formato escolhido | Justificativa | Lint ou verificação |
|---|---|---|---|---|

## Visão de contexto e contêineres (C4 níveis 1 e 2)
```mermaid
%% diagrama de contexto e contêineres
```

## Visão de componentes (C4 nível 3)
ABBs e seus SBBs.

## Visão de implantação
Ambientes, nós, plataforma e escala declarada no CAP-xxx.

## Dados e consistência
<!-- Para cada entidade e operação relevante: modelo de armazenamento, replicação e atraso aceito, chave de partição, isolamento ou mecanismo para invariante, consistência exigida, mensageria (outbox, CDC) e idempotência, evolução de esquema. Ver data-intensive-patterns.md. -->

## Otimizações dentro da stack atual
<!-- Antes de qualquer troca. Cada item com o gargalo medido, se houver. -->

## Segurança
Fronteiras de confiança, autenticação e autorização por fronteira, segredos, entrada para o threat model do security-testing.

## Privacidade
Fluxo de dado pessoal de ponta a ponta, cópias (réplica, cache, log, lakehouse, backup) e retenção.

## Observabilidade
Logs sem PII, métricas por operação (RED), traces distribuídos, health checks, alertas e SLO.

## Operação
Deploy, flags, migração, rollback, capacidade, custo de infraestrutura e de licença.

## Testabilidade
Pontos de costura para testes de unidade, integração, contrato e e2e.

## Regras arquiteturais
| FF | Regra | Origem | Teste |
|---|---|---|---|
| FF-001 | | ADR-xxx ou QAS-xxx | tests/architecture/FF-001_<nome>.test.<ext> |

## Riscos arquiteturais
| R | Descrição | Probabilidade | Impacto | RNF ou QAS afetado | Dono | Plano |
|---|---|---|---|---|---|---|
| R-001 | | baixa · média · alta | baixo · médio · alto | | | |

## Plano em fatias verticais e migração
## Dependências novas (justificativa, licença, CVE)
## Questões abertas (dono e prazo)
