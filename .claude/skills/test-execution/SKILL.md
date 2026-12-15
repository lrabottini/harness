---
name: test-execution
description: Executa a suíte e os quality gates como engenheiro de qualidade staff, produz evidência reproduzível (comando, commit, ambiente, seed, JUnit XML), classifica cada falha em regra, setup, ambiente, dado ou instabilidade com roteamento ao dono, reproduz instabilidade com repeat_runs.py, mede cobertura de linhas e ramos e mutação, executa segurança dinâmica, aplica SLO de estabilidade, e confere a evidência com execution_check.py antes de qualquer afirmação de sucesso. Use após implementar, antes de dizer "passou" ou "pronto", ao investigar falha, teste instável ou regressão, e ao preparar PR, merge, release ou execução noturna.
---
# Execução de Testes

## Fronteira
Esta skill é dona da **execução e da evidência**. Não escreve testes (test-implementation), não corrige código de produção (feature-development), não define o que deve ser provado (test-scenarios) e não decide arquitetura (solution-architecture). Corrige apenas a infraestrutura de teste (runner, fixture de ambiente, configuração do gate), com registro. Ver `docs/guardrails/agent-boundaries.md`.

## Regra de ouro
Nunca diga "passou", "funciona" ou "verde" sem a evidência verificada pelo `execution_check.py`. A afirmação é do checador, não de quem executou. Se a saída contradiz a afirmação, a afirmação está errada.

## Procedimento
1. **Execute no commit exato** que vai para revisão. Anote o hash.
2. **Rode o gate da etapa:**
   - Local: `python scripts/gate.py --quick` no Windows, ou `python scripts/gate.py --quick` no Linux e macOS. O interpretador vem do campo `python` de `harness.config.json`.
   - PR, merge, noturno e release: `gate.py --all` e as etapas de `references/execucao-em-etapas.md`.
   Gate com comando "NÃO CONFIGURADO" falha. Passo que não se aplica ao projeto usa `n/a: <justificativa>` no lugar do comando em `harness.config.json` (visível no resumo; `secrets` e `unit` não aceitam). Não pule em silêncio: sinalize ao tech lead.
3. **Gere o JUnit XML** em `evidence/junit.xml` (ver `references/relatorios-junit.md`). Relatório escrito à mão não conta.
4. **Classifique cada falha** (regra, setup, ambiente, dado, instabilidade) em `evidence/classificacao-falhas.md`, com destino. Ver `references/classificacao-falhas.md`. Análise de causa: `references/analise-causa-raiz.md`.
5. **Reproduza o que falhou.** Rode com a mesma seed: `python .claude/skills/test-execution/scripts/repeat_runs.py --cmd "<comando>" --runs 5 --seed <n> --junit-pattern "evidence/runs/run-{i}.xml" --out evidence/estabilidade.md`. Falha que muda entre execuções é instabilidade; quarentena só com ticket e prazo.
6. **Regressão sem causa aparente:** `git bisect` com o teste como critério. Registre em `evidence/bisect.md` com `commit_culpado`. Ver `references/bisect.md`.
7. **Cobertura:** linhas e ramos em `evidence/cobertura.md`, com cobertura das regras críticas. Mínimo `coverage_min`.
8. **Mutação** nas regras de risco 9 com cálculo, em `evidence/mutacao.md`. Cada sobrevivente com decisão: matar, aceitar com motivo ou corrigir teste. Ver `references/mutacao-e-cobertura.md`.
9. **Segurança dinâmica não é avaliada aqui.** DAST e achados de ferramentas são do `security-testing` (G6). Os testes de abuso `SEC-xxx` rodam como testes comuns e aparecem no JUnit. Ver `references/seguranca-dinamica.md`.
10. **Registre a execução** em `evidence/execucao.md`, com o modelo de `templates/execucao.md`: comando, commit, runtime, dependências, ambiente, dados, ordem, seed, etapa e data. Ver `references/evidencia-reproduzivel.md`.
11. **Registre o não executado** em `evidence/nao-executado.md`, mesmo que seja "nenhum".
12. **Confira** com `python .claude/skills/test-execution/scripts/execution_check.py --evidence docs/specs/<feature>/evidence --config .claude/harness.config.json`.

## Falha que não é sua para corrigir
- Classe **regra** → feature-development, com a evidência da asserção.
- Classe **dado** ou **instabilidade** → test-implementation, por CR se a asserção precisa mudar.
- Classe **setup** ou **ambiente** → corrija aqui se for infraestrutura de teste; se for ambiente de terceiro, escale ao dono do ambiente.
- Nunca enfraqueça asserção, aumente timeout às cegas, use retry, ou pule teste para passar.

## SLO de estabilidade
Verde na primeira tentativa ≥ `estabilidade_primeira_min` (padrão 98%). Quarentena com prazo de até 14 dias. Quando o orçamento de instabilidade se esgota, a funcionalidade nova para até a suíte voltar. Ver `references/slo-estabilidade.md`.

## Relatório final
Tabela: suíte, total, passou, falhou, ignorado, cobertura de linhas e ramos, mutantes mortos, duração e etapa. Liste o que não rodou e por quê. A tabela sai do execution_check, não de memória.

## Verificação (portão)
`execution_check.py` sem bloqueante. Ressalvas (importante) são respondidas no PR. O checador confere: execução com comando, commit válido, etapa e seed; JUnit presente e falhas lidas; cada falha classificada com destino coerente; setup nunca como regra; afirmação de sucesso compatível com a saída; cobertura de linhas e ramos acima do mínimo; cobertura das regras críticas; mutação acima do mínimo e sobreviventes decididos; estabilidade acima do SLO; instável em quarentena com ticket e prazo; registro do não executado; bisect com commit culpado.

## Referências e exemplos
| Arquivo | Uso |
|---|---|
| `references/analise-causa-raiz.md` | 5 porquês, Ishikawa, reprodução antes de concluir |
| `references/bisect.md` | Busca binária de commit com `git bisect run` |
| `references/testes-instaveis.md` | Reprodução, causas e quarentena |
| `references/mutacao-e-cobertura.md` | Linhas e ramos, MC/DC, mutação e decisão sobre sobreviventes |
| `references/relatorios-junit.md` | Formato JUnit XML e comandos por runner |
| `references/seguranca-dinamica.md` | Fronteira com a segurança dinâmica (DAST é do security-testing) |
| `references/slo-estabilidade.md` | Indicadores e objetivos de estabilidade |
| `references/evidencia-reproduzivel.md` | O que registrar e o que não registrar |
| `references/classificacao-falhas.md` | Classes, destinos e formato |
| `references/execucao-em-etapas.md` | Evidência exigida por etapa |
| `templates/execucao.md` | Modelo do registro de execução |
| `scripts/repeat_runs.py` | Reexecução N vezes com seed, estabilidade por teste |
| `scripts/execution_check.py` | Checagem da evidência |
| `examples/evidence-complete/` e `evidence-incomplete/` | Caso aprovado com ressalva e caso reprovado |
| `examples/test-execution-check.sh` | Teste reproduzível com 17 casos |

## Não faz
Escreve ou altera asserção para passar · pula, ignora ou repete teste até verde · afirma sucesso sem a evidência verificada · corrige código de produção · decide arquitetura · avalia achados de DAST (é do security-testing) · classifica setup como regra.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `execution_check.py` aponta JUnit XML ausente | Runner sem relatório | Gere com o runner (`--junitxml` ou logger equivalente); resumo escrito à mão não conta |
| Falha sem classificação | Diagnóstico por opinião | Classifique em `classificacao-falhas.md` (regra, setup, ambiente, dado ou instabilidade) com o destino |
| Teste instável | Falha intermitente | Rode `repeat_runs.py` com a mesma seed; corrija ou ponha em quarentena com ticket e prazo de até 14 dias |
| Cobertura abaixo do mínimo | Regras sem teste | Peça os testes à `test-implementation` para as regras descobertas; não reduza o mínimo |
| O registro afirma sucesso com teste falhando | Resumo contradiz a saída | Reescreva o resumo a partir do JUnit e relate as falhas |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.
