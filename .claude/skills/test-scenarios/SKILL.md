---
name: test-scenarios
description: Projeta os cenários de teste a partir da especificação aprovada, em ATDD e BDD (Dado/Quando/Então com valores), com técnicas explícitas (partição, valor-limite, tabela de decisão, transição de estados, duplicidade, ordem, concorrência, falha, propriedade, abuso, carga), derivação sistemática dos erros, mensagens, estados, autorização, LGPD, QAS e SLO, priorização por risco e pirâmide de níveis, verificada por scenarios_check.py. Use depois da especificação e da arquitetura aprovadas e antes de escrever testes, ou quando pedirem plano de testes, casos de teste, critérios de aceite executáveis, matriz de cobertura, teste de regressão, teste exploratório ou "o que testar".
---
# Cenários de Teste

## Fronteira
Esta skill é a **dona** dos cenários: o que deve ser provado, com qual técnica, em qual nível, com qual oráculo e com qual prioridade (ver `docs/guardrails/agent-boundaries.md`). Não escreve código de teste (`test-implementation`), não executa testes nem gates (`test-execution`), não define o comportamento (`spec-writing`) nem os QAS e SLO (`solution-architecture`, `spec-writing`). Não altera a especificação: se ela não permite derivar um cenário, abre CR.

## Entradas
1. `02-spec.md` aprovado no G1: comportamentos, modelo canônico (OP, MSG), estados, matriz de autorização, modelo de dados com classe, metas de RNF.
2. `03-architecture.md` aprovado no G2, quando existir: cenários de qualidade (QAS) e fronteiras.
3. Regras de negócio com faixas numéricas (da spec, seção de regras).

## Ciclo de trabalho
Use **ATDD** para a camada de aceitação e **BDD** para a linguagem (ver `references/atdd-tdd-bdd.md`):
1. **Descoberta (Example Mapping):** com PO e dev, transforme cada regra em exemplos concretos. Dúvida vermelha bloqueia o cenário.
2. **Formulação:** cada exemplo vira CEN com origem, técnica, nível, categoria, prioridade e Dado · Quando · Então com valores.
3. **Derivação sistemática:** rode as derivações abaixo para não depender de memória.
4. **Priorização:** risco (probabilidade × impacto) define P1, P2 ou P3.
5. **Verificação:** `scenarios_check.py` deve sair com código 0.
6. **Entrega ao TDD:** a test-implementation transforma cada CEN em teste de aceitação vermelho e desdobra em testes unitários e de integração.

## Derivação sistemática (a parte que a versão anterior deixava ao critério de quem escrevia)
- **Cada RF:** pelo menos um positivo e um negativo.
- **Cada erro de OP:** um cenário que provoca o erro na condição declarada e confere o código (`erro-condicao`).
- **Cada OP idempotente:** repetição e prova de efeito único (`duplicidade`).
- **Cada entrada com limite na OP:** abaixo, no limite e acima (`valor-limite`).
- **Cada MSG com entrega pelo menos uma vez:** mesma mensagem duas vezes (`duplicidade`).
- **Cada MSG com tratamento de falha:** falha forçada e verificação do destino (`falha-dependencia`).
- **Cada MSG com ordenação:** entrega fora de ordem (`ordem`).
- **Cada transição de estado:** uma válida (positiva) e pelo menos uma proibida (negativa) (`transicao-estado`).
- **Cada papel da matriz de autorização:** ação permitida, negada, recurso alheio e escalada (`abuso`, `tabela-decisao`).
- **Cada campo de classe pessoal ou sensível:** mascaramento, retenção, acesso e exclusão (`particao`, categoria `lgpd`).
- **Cada RNF com SLO:** cenário de carga com oráculo do SLO (`carga`, nível `performance`).
- **Cada QAS da arquitetura:** cenário de carga, pico ou falha conforme o estímulo (`carga`, `falha-dependencia`).
- **Cada regra com faixa numérica:** invariante para entradas geradas (`propriedade`).

Detalhes em `references/tecnicas-de-projeto.md`, `references/seguranca-lgpd-cenarios.md` e `references/nfr-qas-cenarios.md`.

## Formato (`04-test-scenarios.md`, template em `templates/04-test-scenarios.md`)
```
### CEN-012 · falha repetida do consumidor de notificação
- origem: MSG-001
- tecnica: falha-dependencia
- nivel: integracao
- categoria: falha
- prioridade: P1
- risco: 6
- dado: o consumidor falha 3 vezes seguidas ao processar MSG-001 do pedido P-100
- quando: o limite de 3 tentativas é atingido
- entao: a mensagem vai para a fila de análise e um alerta é emitido com P-100
- massa: falha simulada (duble)
```
- `origem` aponta para RF, RN, OP, MSG, RNF, QAS, `AUT-<papel>` ou `ESTADO-<estado>`. Cenário sem origem não existe.
- `entao` tem valor concreto: status, código, número, identificador ou mensagem exata. Palavras como "funciona", "ok", "corretamente" são oráculo vago e são recusadas.
- `massa` é sintética. Dado real é bloqueante, e o scanner da harness confere.

## Níveis e pirâmide
Unitário e integração em maioria. E2E só para jornada crítica, até 30% dos cenários. Contrato para cada OP e MSG exposta a outro time. Performance e segurança têm ambiente próprio. Detalhes em `references/niveis-e-piramide.md`.

## Testes de propriedade e mutação
Regras com faixa numérica recebem invariante (`propriedade`). Regras de risco 9 com cálculo entram no conjunto de mutação, executado pela test-execution (`references/priorizacao-por-risco.md`).

## Teste exploratório
Áreas de risco recebem um charter com missão, área, duração e oráculo (`references/exploratorio.md`). O achado vira CEN automatizado sempre que possível.

## Portão G3
`python .claude/skills/test-scenarios/scripts/scenarios_check.py docs/specs/<feature>/04-test-scenarios.md --spec docs/specs/<feature>/02-spec.md --arch docs/specs/<feature>/03-architecture.md` deve sair com código 0 antes da aprovação. Use `--all` para a fila completa e `--json` para automação.

O checador confere: campos obrigatórios; nível, técnica e categoria válidos; oráculo concreto; origem existente na spec ou na arquitetura; cobertura positiva e negativa de cada RF; erro declarado com cenário; idempotência, limites, duplicidade, falha e ordem onde a spec exige; transições válidas e proibidas; cada papel da autorização; cada campo pessoal ou sensível; SLO e QAS com cenário de carga; proporção da pirâmide; PII nos cenários. Também sugere charter exploratório e propriedade quando cabem.

## Referências e exemplos
| Arquivo | Uso |
|---|---|
| `schema/test-deliverable.json` | Modelo: campos, técnicas, níveis, categorias, destinatários. Copie para `docs/test-schema.json` para adaptar |
| `references/atdd-tdd-bdd.md` | Ciclo ATDD, TDD e BDD e as fronteiras de cada prática |
| `references/tecnicas-de-projeto.md` | Técnicas e escolha por tipo de origem |
| `references/niveis-e-piramide.md` | Níveis, justificativa de e2e, anti-padrões |
| `references/priorizacao-por-risco.md` | Matriz de risco e mutação |
| `references/nfr-qas-cenarios.md` | Cenários de carga, pico, falha e SLO |
| `references/seguranca-lgpd-cenarios.md` | Autorização, entrada e LGPD |
| `references/exploratorio.md` | Charter e heurísticas |
| `examples/04-test-scenarios.complete.md` | Referência aprovável (exit 0) |
| `examples/04-test-scenarios.incomplete.md` | Caso com lacunas (exit 1) |

| `references/oraculos-de-teste.md` | Fontes de oráculo e HICCUPPS (Bach) |
| `references/teste-combinatorio-pairwise.md` | Cobertura de pares e combinações (NIST) |
| `references/teste-de-transicao-de-estados.md` | Estados × eventos, transições proibidas (Beizer) |

## Não faz
Escreve código de teste · executa testes ou gates · altera a especificação ou a arquitetura · define o oráculo sem o valor vindo da regra · aprova o próprio conjunto sem o checador.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `scenarios_check.py` aponta RF sem cenário positivo e negativo | Cobertura só do caminho feliz | Acrescente os dois cenários, com valor concreto no resultado |
| Oráculo sem valor esperado | Resultado descrito em prosa | Troque por valor concreto (ex.: saldo de 5 para 7) |
| Pirâmide com e2e acima de 30% | Regra de negócio testada pela interface | Mova para unitário ou integração; deixe e2e para jornadas críticas |
| Cenário cita origem inexistente | ID de RF, RN, OP ou MSG errado | Corrija o ID contra a spec aprovada; não crie requisito para encaixar o cenário |
| Campo pessoal sem cenário de privacidade | Cobertura de LGPD ausente | Acrescente o cenário de categoria `lgpd` (mascaramento ou retenção) |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.
