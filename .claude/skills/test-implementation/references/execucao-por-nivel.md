# Execução por nível no pipeline

A test-implementation escreve os testes. A test-execution roda. Este mapa diz em qual etapa cada nível deve rodar, para que o feedback chegue no tempo certo.

| Etapa | Níveis | Tempo-alvo | Gate |
|---|---|---|---|
| Pré-commit (local) | Unitários do que mudou, lint, tipos, segredos | até 2 min | `gate.py --quick` |
| Pull request | Unitários completos, integração, contrato, regressão | até 15 min | `gate.py --all` (sem e2e e performance) |
| Merge na principal | E2e de jornada crítica, smoke de performance | até 30 min | pipeline de merge |
| Noturno | Mutação das regras críticas, soak, propriedade com mais casos | janela noturna | relatório |
| Release | Performance completa, segurança dinâmica, e2e completo | conforme release | portão de release |

## Observações para o harness
- O `gate.py --quick` atual não roda integração. Para a matriz acima, a integração entra no PR, o que exige ajuste de `gate.py` e de `harness.config.json` pelo dono do harness (CODEOWNERS).
- Teste que demora mais que o tempo-alvo da etapa é movido para a etapa seguinte, com aviso no PR. Não é removido.
- Teste de performance nunca roda em ambiente compartilhado com testes funcionais.
