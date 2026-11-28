# 02 · Especificação — <ticket>-<slug>
**Versão:** · **Aprovado por (G1):** · **Data:** · **Modo:** completa | delta | mínima

<!-- Sem tecnologia: a escolha é da arquitetura. Só cite tecnologia em linha com RC-xxx e origem.
     Campos vazios viram perguntas: python3 .claude/skills/spec-writing/scripts/spec_check.py <este arquivo> -->

## 1. Contexto e objetivo
## 2. Escopo e fora de escopo
## 3. Comportamentos por RF
### RF-001 · título
- pre_condicoes:
- fluxo_principal:
- pos_condicoes:
- alternativas:

## 4. Regras de negócio
<!-- RN-xxx com dono e tabela de decisão quando houver combinações. -->

## 5. Modelo canônico de contratos
<!-- Um bloco por OP-xxx (requisição e resposta) ou MSG-xxx (mensagem ou evento). Sem formato de arquivo.
     Ver references/checklist-canonico.md. Se não há interface, escreva a justificativa aqui. -->
### OP-001 · título
- direcao:
- ator:
- autenticacao:
- entradas:
- saidas:
- erros: (cada erro com a condição: "CÓDIGO: descrição, quando …")
- idempotencia:
- efeitos:
- versao:
- exemplo: (sintético)

### MSG-001 · título
- produtor:
- consumidores:
- momento_de_emissao:
- conteudo:
- garantia_de_entrega: no máximo uma vez | pelo menos uma vez | efetivamente uma vez
- ordenacao:
- tratamento_de_falha:
- evolucao:
- exemplo: (sintético)

## 6. Modelo de dados lógico
| Campo | Tipo | Restrição | Classe | Retenção |
|---|---|---|---|---|
<!-- Classe obrigatória: pessoal | sensível | menor | financeiro | público -->

## 7. Estados e transições

## 8. Erros e casos de borda

## 9. Metas de RNF como SLI e SLO
<!-- Ver references/nfr-to-sli.md. Cada RNF-xxx com valor numérico, janela e condição. -->

## 10. Autorização (papel × ação)

## 11. Rollout e rollback (comportamento visível)

## 12. Critérios de aceite
<!-- Um bloco por RF, com Dado/Quando/Então e valores reais. -->

## 13. Decisões deixadas à arquitetura
| DA | Assunto | RNF que deve atender | Restrição (RC-xxx) | Status |
|---|---|---|---|---|
| DA-001 | | | | pendente |

## 14. Rastreabilidade
<!-- RF → RN → OP/MSG → CEN, uma linha por RF, RNF e OP/MSG. -->

## 15. Questões abertas (dono · prazo)
