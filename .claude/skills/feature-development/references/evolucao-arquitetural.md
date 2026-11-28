# Evolução da arquitetura durante a implementação

A arquitetura é aprovada no G2 com as informações que existem naquele momento. Durante a implementação, a realidade aparece: uma premissa cai, uma medição contradiz a capacidade, uma dependência não se comporta como o esperado. Esta página define como a implementação **questiona** a arquitetura, sem nunca **decidir** por ela.

## Quem faz o quê
| Papel | Faz | Não faz |
|---|---|---|
| feature-development | Identifica o gatilho, registra a evidência, abre o AR e pausa a fatia afetada | Muda a arquitetura, troca componente, cria ADR |
| solution-architecture | Analisa o AR, decide, atualiza 03 e ADRs, reaprova o trecho afetado no G2 | Implementa código de produção |
| Humano do G2 | Aprova a decisão da arquitetura quando o impacto é de fase ou de contrato | Substitui a análise técnica |

## Gatilhos (quando abrir AR)
1. **Premissa refutada.** Uma das premissas (`PRE-xxx`) de `03-architecture.md` deixou de valer.
2. **Medição contraria o QAS ou o CAP.** Um teste de carga ou de capacidade mostra que a estimativa estava errada.
3. **Fitness function falhando.** Uma regra `FF-xxx` quebra por causa da implementação, e a regra pode estar errada ou a implementação pode estar.
4. **Nova dependência.** Biblioteca, pacote ou serviço que a arquitetura não previa.
5. **Novo ponto de integração.** Chamada a outro sistema, fila, tópico ou API que não está no desenho.
6. **Restrição descoberta.** Um limite de terceiro, de licença ou de banco que a spec não considerou.
7. **Volume ou formato diferente do previsto.** Dado real mostra cardinalidade, tamanho ou distribuição fora do que o modelo assumiu.
8. **Componente que não cabe no desenho.** O código precisa de responsabilidade que o desenho atribuiu a outro componente.

Não é gatilho: detalhe de implementação que a arquitetura não trata (nome de classe, organização interna).

## Processo
1. **Registre a evidência** antes de qualquer conclusão: o teste, a medição, o trecho de código (arquivo:linha), o log. Sem evidência, não é gatilho, é opinião.
2. **Abra o AR** com `templates/AR.md` em `docs/specs/<feature>/changes/AR-NNN.md`, status `aberto`. Cite o artefato e o ID afetados (DA, QAS, PRE, FF, ADR).
3. **Pause a fatia afetada.** Fatias que não dependem do ponto em questão podem seguir.
4. **Espere a decisão.** A arquitetura responde com: aceito (atualiza 03 ou cria ADR), recusado (com a justificativa) ou aceito com ressalva (com o limite e o prazo para rever).
5. **Retome** com a decisão registrada no AR e no STATUS.md. Nunca retome só com a resposta verbal.

## Premissas: revisão ao fim de cada fatia
Ao fim de cada fatia, atualize `evidence/premissas.md` com o status de cada `PRE-xxx` da arquitetura:

| PRE | Premissa (resumo) | Status | Evidência |
|---|---|---|---|
| PRE-001 | Pico de 200 req/s com p95 ≤ 800 ms | confirmada | PERF-001 |
| PRE-002 | Tabela de pedidos cabe em um nó | refutada | medição de 2026-12-03: 3x o volume previsto |

Status possíveis: `confirmada`, `refutada`, `nao verificada`. Premissa refutada sem AR é bloqueante no dev_check.

## Quando não esperar a decisão
Nunca. Se a decisão demora, o trabalho que depende dela fica parado. O dev pode continuar em outro trecho independente e documentar o que ficou pendente. Não é permitido implementar a alternativa mais provável "para não atrasar".

## O que o AR não pode fazer
- Mudar o escopo da feature (isso é CR, com o dono da spec).
- Mudar a regra de negócio (isso é da spec).
- Fechar o próprio AR.

## Como o checador verifica
O `dev_check.py` bloqueia o merge quando há: AR aberto ou pendente; premissa refutada sem AR ou ADR citando o ID; fitness function falhando sem AR; dependência nova sem ADR ou AR sobre dependência. Ponto de integração novo sem AR ou ADR sobre integração é importante.
