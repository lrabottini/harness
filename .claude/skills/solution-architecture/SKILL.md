---
name: solution-architecture
description: Define a arquitetura de solução a partir do contexto real do projeto e das metas de RNF, decidindo se a stack atual atende, deve ser otimizada ou se componentes devem mudar, com cenários de qualidade, modelo de capacidade, prova de performance, padrões arquiteturais (TOGAF ADM e padrões de microsserviços de Chris Richardson, dados intensivos), fitness functions, ADRs com reversibilidade e handoff verificado. Use após a especificação e antes da implementação, ou quando pedirem arquitetura, desenho, ADR, escolha de tecnologia, avaliação de performance, "a stack aguenta", formato de API, decomposição em serviços, consistência de dados ou comparação de componentes.
---
# Arquitetura de Solução

## Fronteira
Esta skill é a **única dona** de tecnologia, componentes, formato de contrato, padrões arquiteturais, estratégia de performance e operação (ver `docs/guardrails/agent-boundaries.md`). Não altera requisitos (01) nem especificação (02), não decide regra de negócio, não escreve cenários de teste e não implementa código de produção. Se a spec ou o requisito for impossível de atender, abre CR para o dono.

## Entradas
1. `01-requirements.md`: RNF com métrica numérica e condição de medição.
2. `02-spec.md`: modelo canônico de contratos, classes de dado, SLI/SLO e lista de `DA-xxx`.
3. Repositório do projeto, somente leitura.
4. Dado de produção, quando a lacuna exige: pelo procedimento de `references/prod-context-procedure.md`.

## Passo 1: contexto do projeto
`python .claude/skills/solution-architecture/scripts/scan_stack.py <raiz> --out docs/specs/<feature>/03-stack-context.md`
Lacunas do inventário viram perguntas ao time. Dado de produção que falta é pedido pelo formulário `templates/prod-context-form.md`, nunca colado no chat. Nenhum valor de configuração é lido.

## Passo 2: princípios e direcionadores
Liste de três a cinco princípios de arquitetura da feature (ex.: "dado pessoal só em serviço com classe declarada"). Cada princípio é critério de decisão nas ADRs. Use o TOGAF como referência de processo: ABB para capacidade lógica, SBB para implementação física (`references/architecture-patterns.md`).

## Passo 3: cenários de qualidade
Transforme cada RNF em QAS com fonte, estímulo, artefato, ambiente, resposta e medida (`references/quality-scenarios.md`). A medida é a mesma do SLO da spec. Se o QAS não fecha com a meta, abra CR; a arquitetura não muda a meta.

## Passo 4: modelo de capacidade
Antes de medir, estime com `scripts/capacity_model.py` (Little, utilização alvo, Amdahl) e registre o resultado em `CAP-xxx` com as premissas (`references/capacity-model.md`). Se a conta não fecha com a stack atual, o veredito passa a depender de otimização ou troca com prova.

## Passo 5: adequação da stack por RNF
Para cada RNF, preencha a tabela de Adequação: RNF, QAS, componentes do inventário, risco, veredito (`atende`, `ajustar`, `trocar` ou `sem medição`) e plano de medição. Perguntas por família de componente em `references/stack-fit.md`.

## Passo 6: regra de troca
Otimizar primeiro: medir o gargalo, depois índices e consultas, pooling, cache, lotes, configuração do runtime e protocolo de serialização. Trocar componente só com todos os itens:
- gargalo medido, não suposto;
- prova `PERF-xxx` que passa em `perf_evidence_check.py` (`references/performance-evidence.md`);
- custo, licença e operação;
- plano de migração com rollback, preferencialmente incremental (strangler);
- restrição de contrato externo considerada;
- ADR com reversibilidade.

## Passo 7: padrões arquiteturais
Escolha o estilo antes dos padrões. Monolito modular é válido. Microsserviços exigem QAS que os justifique (autonomia de time, escala independente, implantação independente, isolamento de falha). Para cada padrão de `references/architecture-patterns.md` (Richardson) e de `references/data-intensive-patterns.md` que for adotado, registre: problema, QAS que o motiva, ABB, SBB e custo aceito. Padrão sem QAS não entra.

Regras obrigatórias:
- Nenhum serviço acessa o banco de outro serviço.
- Toda operação que atravessa serviços declara o padrão de transação (saga, compensação ou consistência eventual).
- Todo consumidor de mensagem é idempotente.
- Toda escolha de consistência, isolamento e replicação aparece com o QAS e o atraso aceito.

## Passo 8: decisões e ADRs
Resolva cada `DA-xxx` com status `decidido` e ADR. Decisão relevante que não veio da spec também vira ADR (`templates/adr.md`), com contexto, no mínimo duas alternativas mais "não fazer", consequências, reversibilidade (`mão única` ou `mão dupla`) e data de revisão. Decisão de mão única (modelo de dados, protocolo público, formato de evento publicado) exige análise mais profunda e revisão mais cedo. Decisão de mão dupla (cache, configuração, parâmetro) pode ser tomada com menos cerimônia.

## Passo 9: contrato
A spec define o modelo canônico. Você escolhe o formato pela família de interface (`references/contract-formats.md`) e produz o artefato, conferindo que cada OP e MSG está nele com o mesmo nome, erros e exemplos. Quebra de compatibilidade exige ADR de versionamento.

## Passo 10: visões e transversais
Organize o documento em visões (C4: contexto, contêineres, componentes; implantação; dados) e nas seções de segurança (fronteiras de confiança para o threat model), privacidade (fluxo de dado pessoal de ponta a ponta), observabilidade (logs sem PII, métricas, traces, SLO) e operação (deploy, flags, migração, rollback, capacidade e custo).

## Passo 11: regras arquiteturais executáveis
Converta as regras que devem ser verdadeiras em fitness functions `FF-xxx` com teste em `tests/architecture/` (`references/fitness-functions.md`). Escolha a ferramenta pela stack detectada. Regra sem teste é recomendação.

## Passo 12: riscos e plano
Registre riscos arquiteturais `R-xxx` com probabilidade, impacto, dono e plano. Cada risco cita o QAS ou o RNF afetado.

## Passo 13: responder a questionamentos da implementação (AR)
Durante a implementação, a feature-development pode abrir AR em `docs/specs/<feature>/changes/AR-NNN.md` quando a evidência contradiz a arquitetura. Você decide. Para cada AR aberto:
1. Leia a evidência. Separe fato de hipótese. Se a evidência é fraca, peça medição antes de decidir.
2. Escolha: **aceito** (atualize 03, ou crie ADR, e reaprove o trecho afetado no G2), **recusado** (com justificativa e o que a implementação deve fazer), ou **aceito com ressalva** (com limite e data de revisão).
3. Atualize a seção Premissas de 03 com o novo status de cada PRE-xxx envolvido.
4. Registre a decisão no próprio AR. Só então a fatia afetada pode seguir.

Você não implementa código de produção para resolver o AR, e não deixa a implementação decidir por você.

## Saída
- `docs/specs/<feature>/03-architecture.md` (`templates/03-architecture.md`)
- `docs/specs/<feature>/03-stack-context.md`
- `docs/specs/<feature>/evidence/perf/PERF-xxx.md` para cada troca
- ADRs em `docs/adr/`
- Testes de fitness em `tests/architecture/`

## Handoff e portão G2
`python .claude/skills/solution-architecture/scripts/check_handoff.py docs/specs/<feature>/` deve sair com código 0. Os verificadores são:
H1 DA decididas com ADR · H2 sem tecnologia na spec fora de RC · H3 veredito por RNF · H4 inventário presente · H5 trocar com ADR, PERF válido · H6 ajustar com dono e prazo · H7 QAS por RNF · H8 modelo de capacidade · H9 ADR com reversibilidade e revisão · H10 FF com teste · H11 riscos completos · H12 padrão com QAS · H13 seções obrigatórias.

Só então pede G2. Apresente as decisões de mão única, os vereditos de trocar e ajustar, os riscos residuais e as alternativas descartadas. Pare até aprovação humana do arquiteto ou tech lead.

## Referências e scripts
| Arquivo | Uso |
|---|---|
| `references/quality-scenarios.md` | Passo 3 |
| `references/capacity-model.md` e `scripts/capacity_model.py` | Passo 4 |
| `references/stack-fit.md` | Passo 5 |
| `references/performance-evidence.md` e `scripts/perf_evidence_check.py` | Passo 6 |
| `references/architecture-patterns.md` | Passos 2 e 7 (TOGAF, microservices.io) |
| `references/data-intensive-patterns.md` | Passo 7 (dados) |
| `references/contract-formats.md` | Passo 9 |
| `references/fitness-functions.md` | Passo 11 |
| `references/prod-context-procedure.md` | Entrada 4 |
| `examples/PERF-001.exemplo.md` | Modelo de prova válida |
| Premissas (seção de 03, H14) | Cada premissa com status; refutada vai a AR |

| `references/atam-avaliacao.md` | Avaliação de trade-offs (ATAM, Kazman, Klein, Clements) |

## Não faz
Altera 01 ou 02 · decide regra de negócio · deixa AR sem resposta · escreve código de produção · define cenários de teste · aprova a própria troca de componente sem humano · obtém configuração de produção por conta própria.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `check_handoff.py` aponta DA decidida sem ADR (H1) | Decisão marcada como decidida, sem registro | Crie o ADR a partir de `templates/adr.md`, com reversibilidade e data de revisão |
| `scan_stack.py` não encontra a stack | Projeto sem manifestos reconhecidos | Preencha o inventário à mão em `03-stack-context.md` e liste as lacunas como perguntas ao time |
| Prova de performance reprovada (PERF-xxx) | Ambiente sem paridade, poucas repetições ou variação alta | Refaça com aquecimento, pelo menos 3 repetições e a duração mínima; `perf_evidence_check.py` diz o critério que falhou |
| A stack não atende um RNF | Tentação de trocar a tecnologia | Otimize primeiro; troque só com gargalo medido, prova PERF válida, custo, migração e ADR |
| Um AR foi aberto pela implementação | A evidência contradiz a arquitetura | Analise a evidência, decida (aceito, recusado ou com ressalva), atualize o 03 ou o ADR e registre no próprio AR |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.
