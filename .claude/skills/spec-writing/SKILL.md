---
name: spec-writing
description: Transforma requisitos confirmados em especificação executável sem presumir tecnologia: comportamento, modelo canônico de operações e mensagens (independente de formato), regras, estados, dados e classes de dado, metas de RNF como SLI/SLO e lista das decisões deixadas à arquitetura. Use depois da análise de requisitos e antes da arquitetura, ou quando pedirem especificação, contrato, regras de negócio formalizadas, critérios de aceite ou "especifica isso".
---
# Especificação

## Fronteira
Esta skill é a **dona** do que o sistema promete (ver `docs/guardrails/agent-boundaries.md`). Não escolhe tecnologia, banco, protocolo, formato de arquivo de contrato, estratégia de performance nem desenho de componentes. Quando algo depende dessas escolhas, ela registra a decisão como `DA-xxx` para a arquitetura resolver.

## Entradas
- `01-requirements.md` com requisitos `confirmado`. Hipótese e inferência ficam como questão aberta, não viram comportamento.
- Metas de RNF já numéricas, herdadas do requisito.

## Saída: `02-spec.md` (template em `templates/02-spec.md`)
1. Contexto e objetivo, com links para `01`.
2. Escopo e fora de escopo.
3. Comportamentos por RF: pré-condições, fluxo principal, alternativas, pós-condições.
4. Regras de negócio (RN) como decisão: tabela de decisão quando houver combinações.
5. **Modelo canônico de contratos**: para cada operação ou mensagem, um ID (`OP-001`, `MSG-001`), direção, parâmetros e tipos, condições, efeitos, erros esperados com condição de cada um, idempotência, garantia de entrega (quando for mensagem), ordenação, autenticação, versão e exemplo sintético. Sem formato de arquivo.
6. Modelo de dados lógico: entidades, campos, restrições, **classe de cada campo** (pessoal, sensível, menor, financeiro, público) e retenção.
7. Estados e transições, quando houver ciclo de vida.
8. Erros e casos de borda.
9. Metas de RNF convertidas em SLI e SLO, com a condição de medição do requisito.
10. Autorização: matriz papel × ação.
11. Rollout e rollback, em termos de comportamento visível (flag, compatibilidade, reversão de dados).
12. Critérios de aceite por RF em Dado/Quando/Então com valores.
13. **Decisões deixadas à arquitetura**: tabela com `DA-xxx`, assunto, RNF que a decisão precisa atender, restrição (`RC-xxx`, se houver) e status `pendente`.
14. Rastreabilidade RF → RN → OP/MSG → CEN.
15. Questões abertas, com dono e prazo.

## Regras de escrita
- **Sem tecnologia.** A única exceção é uma restrição imposta por contrato, lei ou decisor, registrada como `RC-xxx` com origem na mesma linha. `check_handoff.py` reprova o resto.
- Linguagem normativa: **DEVE** para obrigatório, **DEVERIA** para recomendado, **PODE** para opcional (RFC 2119).
- Cada frase é verificável. Sem "adequado", "rápido", "amigável" ou "quando necessário" sem número ou condição.
- Exemplos com dados sintéticos, nunca PII real. Marque CPF e CNPJ de teste com `harness:allow-synthetic`.
- Modelo canônico é independente de formato. A mesma operação deve ser descrita igual, seja HTTP, RPC, mensagem ou arquivo em lote.
- Mudança de comportamento depois do G1 exige CR e reaprovação do G1.

## Como trabalhar
1. Para cada RF confirmado, escreva comportamento e critérios de aceite.
2. Identifique as operações e mensagens que o comportamento exige e preencha o modelo canônico de cada uma.
3. Identifique os pontos em que a escolha técnica muda o comportamento visível (latência, consistência, entrega, disponibilidade). Esses pontos viram `DA-xxx` com o RNF que a decisão deve atender, sem recomendar a solução.
4. Rode `python .claude/skills/spec-writing/scripts/spec_check.py docs/specs/<feature>/02-spec.md --requirements docs/specs/<feature>/01-requirements.md`. Ele devolve a rodada de perguntas (até 5 bloqueantes), agrupada por destinatário (PO, arquiteto, segurança, DPO), e sai com código 1 enquanto houver bloqueante. Envie cada grupo ao destinatário, registre as respostas na spec e rode de novo. Use `--all` para ver a fila completa e `--json` para automação.
5. Repita até não restar questão bloqueante.

## Modos de especificação (proporcional à mudança)
- **Completa:** feature nova ou contrato novo.
- **Delta:** só o que muda, em três listas (adicionado, modificado, removido), referenciando a spec anterior.
- **Mínima:** correção de bug que não muda contrato; registra o comportamento esperado e o teste de regressão.

## Portão G1
Só se pede aprovação com `spec_check.py` sem bloqueante (exit 0).
Apresente as regras decididas, as questões abertas, os DA-xxx e os riscos. Pare até aprovação humana. A aprovação do G1 não cobre tecnologia, que é do G2.

| `examples/test-spec.sh` | Teste reproduzível com 14 casos |

| `references/dominio-ddd.md` | Linguagem ubíqua, contexto delimitado e agregados (Evans, Vernon) |
| `references/idempotencia-e-semantica-de-entrega.md` | Garantias de entrega e idempotência (Kleppmann) |
| `references/erros-de-contrato-rfc9457.md` | Erros como contrato: código estável, condição e retentabilidade |

## Não faz
Escolhe banco, protocolo, formato de contrato, componente ou estratégia de performance · define cenários de teste · escreve código · decide regra de negócio sozinha (regra sem dono vira pergunta).

## Referências e exemplos
| Arquivo | Quando ler |
|---|---|
| `schema/spec-deliverable.json` | Modelo do entregável: seções, campos obrigatórios, destinatários e vocabulário. Copie para `docs/spec-schema.json` para adaptar à empresa |
| `references/especificacao-por-exemplo.md` | Exemplos concretos como especificação (Adzic) |
| `references/linguagem-normativa-rfc2119.md` | DEVE, DEVERIA, PODE com significado fixo (RFC 2119 e 8174) |
| `references/contratos-pre-pos-invariantes.md` | Pré-condição, pós-condição e invariante (Meyer) |
| `references/tabelas-de-decisao-e-estados.md` | Tabelas de decisão e de estados (DMN) |
| `references/versionamento-de-contrato-spec.md` | Política de versão e compatibilidade declarada |
| `references/checklist-canonico.md` | Ao preencher o modelo canônico de operações e mensagens |
| `references/nfr-to-sli.md` | Ao converter metas de RNF em SLI e SLO |
| `examples/02-spec.incomplete.md` | Para ver o checador apontar lacunas (exit 1) |
| `examples/02-spec.complete.md` | Referência de especificação aprovável (exit 0) |

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `spec_check.py` pergunta a classe de dado de um campo | Campo sem classe (pessoal, sensível, menor, financeiro, público) | Proponha a classe com a justificativa e deixe a validação para a `lgpd-privacy-review`; não deixe vazio |
| O critério de aceite é recusado | Texto em prosa, sem Dado/Quando/Então ou sem valor concreto | Reescreva com valores (ex.: pedido P-100 com 2 itens) e rode `spec_check.py` de novo |
| A spec cita tecnologia (banco, broker, protocolo) | Decisão de arquitetura dentro da spec | Mova para uma decisão DA-xxx ligada a um RNF, ou registre uma restrição RC-xxx com origem |
| Termo vago ('rapidamente') é bloqueado | Falta a meta numérica | Peça o número ao dono do requisito (SLI e SLO); sem resposta, deixe a DA pendente ligada ao RNF |
| RNF sem SLI e SLO numéricos | O número do identificador (RNF-001) não conta como meta | Escreva o percentil, o valor e a janela de medição |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.
