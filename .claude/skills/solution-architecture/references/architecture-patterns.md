# Padrões arquiteturais de referência

Três fontes complementares. Cada uma responde a uma pergunta diferente: o TOGAF organiza o processo e os artefatos, o catálogo de Chris Richardson (microservices.io) traz padrões de decomposição e de sistemas distribuídos, e a literatura de dados intensivos (seção separada) trata de armazenamento, replicação e consistência.

## 1. TOGAF (The Open Group) — como usar em escala de solução

O TOGAF 10 descreve o Architecture Development Method (ADM), um ciclo iterativo com fases: Preliminar, A (visão), B (negócio), C (dados e aplicação), D (tecnologia), E (oportunidades e soluções), F (planejamento da migração), G (governança da implementação) e H (gestão de mudança), com gestão de requisitos no centro. Ele separa **Architecture Building Blocks (ABB)**, que descrevem a capacidade necessária de forma lógica, de **Solution Building Blocks (SBB)**, que são a implementação física escolhida.

Uso neste harness, em escala de solução e não de empresa:
- **Princípios de arquitetura:** lista curta de princípios (ex.: "dado pessoal só entra em serviço com classe declarada") registrada no início do 03 e usada como critério nas ADRs.
- **ABB:** componentes lógicos do desenho (ex.: "serviço de cancelamento", "publicação de eventos", "consulta de estoque").
- **SBB:** o que implementa cada ABB (ex.: "SQL Server", "API REST"). A troca de SBB não muda ABB, e isso permite trocar tecnologia sem reabrir a spec.
- **Visões por preocupação (ISO/IEC/IEEE 42010):** contexto, componentes, dados, implantação, segurança. Cada visão tem seu público.
- **Fases do ADM como etapas da arquitetura:** Preliminar (princípios e restrições), B/C/D (ABB de negócio, dados, aplicação e tecnologia), E (escolha de SBB e plano de implementação), F (migração), H (mudança posterior, com revisão das ADRs).
- **O que não se usa:** a governança empresarial completa do TOGAF (comitês, repositório de empresa, catálogo de todos os sistemas). Isso exigiria escopo que o harness não tem.

## 2. Microservice Architecture — padrões de Chris Richardson (microservices.io)

Richardson organiza padrões por problema. Antes de escolher qualquer um, a decisão de estilo vem primeiro: um **monolito modular** (ou monolithic architecture, com módulos de fronteira clara) é uma opção válida e muitas vezes a melhor. Microsserviços se justificam por autonomia de times, escala independente, implantação independente e isolamento de falha, e custam complexidade distribuída. A decisão precisa de cenário de qualidade que a justifique.

| Problema | Padrões | Quando aplicar | Custo |
|---|---|---|---|
| Decompor o sistema | Decompose by business capability; Decompose by subdomain; Self-contained service; Service per team | Limites que acompanham capacidade de negócio ou subdomínio (DDD) e times | Fronteiras erradas geram chamadas em cadeia |
| Migrar de legado | Strangler Application; Anti-corruption layer | Substituição incremental com proteção do modelo novo | Convivência temporária de dois sistemas |
| Dados | Database per Service; Shared database (geralmente evitar) | Cada serviço é dono dos seus dados | Consultas entre serviços exigem outro padrão |
| Transações distribuídas | Saga; API Composition; CQRS; Domain event | Operação que atravessa serviços sem transação global | Compensação, consistência eventual, mais testes |
| Mensageria confiável | Transactional outbox; Transaction log tailing; Polling publisher | Evento publicado só se a transação local foi confirmada | Tabela extra e publicador a operar |
| Estado por eventos | Event sourcing; Command-side replica | Auditoria completa, reconstrução de estado, histórico como requisito | Curva de aprendizado e evolução de eventos |
| Comunicação | Remote Procedure Invocation; Messaging; Domain-specific protocol; Idempotent Consumer | Síncrono quando a resposta é necessária; mensageria para desacoplar; consumidor idempotente sempre | Latência de cauda em cadeia; entrega at-least-once |
| Entrada externa | API gateway; Backend for front-end | Um ponto de entrada com autenticação, limites e agregação | Ponto único que precisa de alta disponibilidade |
| Descoberta | Client-side discovery; Server-side discovery; Service registry; Self registration | Quando os endereços mudam com a implantação | Mais peças operacionais |
| Confiabilidade | Circuit Breaker; timeouts e retentativas com limite | Dependência que pode degradar | Ajuste fino de limites |
| Segurança | Access Token | Propagação de identidade entre serviços | Gestão de tokens e expiração |
| Observabilidade | Distributed tracing; Application metrics; Log aggregation; Health check API; Audit logging | Diagnosticar em produção sem adivinhar | Custo de coleta e armazenamento |
| Testes | Service Component Test; Consumer-driven contract test; Consumer-side contract test | Validar contrato entre times sem ambiente integrado completo | Manutenção dos contratos |
| Implantação | Service instance per Container; Serverless deployment; Service deployment platform | Escolha de plataforma conforme o time e a carga | Acoplamento à plataforma |
| Configuração | Externalized configuration; Microservice chassis / Service template | Mesma configuração em vários ambientes; base comum para novos serviços | Governança do template |

**Regras que o harness aplica a partir de Richardson:**
- Nenhum serviço acessa o banco de outro serviço (Database per Service). Isso vira fitness function (ver `references/fitness-functions.md`).
- Toda operação que atravessa serviços declara o padrão de transação (saga, compensação ou eventual).
- Todo consumidor de mensagem é idempotente, e a garantia de entrega vem da spec (MSG-xxx).
- Toda decisão de decomposição cita o critério (capacidade de negócio, subdomínio ou time) e o cenário de qualidade que a justifica.

## 3. Padrões para aplicações de dados intensivos

Ver `references/data-intensive-patterns.md`. Ele cobre replicação, particionamento, níveis de isolamento, consistência, processamento em lote e em fluxo, CDC e evolução de esquema, com as perguntas de decisão para cada um.

## Como registrar o padrão escolhido
No 03-architecture.md, a seção "Padrões adotados" lista cada padrão com: problema, cenário de qualidade (QAS-xxx) que o motiva, ABB onde se aplica, SBB que o implementa e o custo aceito. Padrão sem QAS é ornamento e não entra.
