# Execução em etapas: o que roda em cada momento

O mapa completo está em `test-implementation/references/execucao-por-nivel.md`. Esta página é o que a test-execution aplica.

| Etapa | Quem executa | O que roda | Evidência exigida |
|---|---|---|---|
| commit | Dev, local | Unitários do que mudou, lint, tipos, segredos (`gate.py --quick`) | Não exige arquivo; o gate local precisa passar |
| pr | CI | Unitários completos, integração, contrato, regressão (`gate.py --all`, sem e2e e performance) | execucao.md, junit.xml, cobertura.md, classificacao-falhas.md, nao-executado.md |
| merge | CI | E2e de jornada crítica, smoke de performance | Mesmo conjunto do pr, mais e2e |
| noturno | CI agendado | Mutação, soak, propriedade com mais casos, repetição de estabilidade | mutacao.md, estabilidade.md |
| release | Time de release | Performance completa, DAST, e2e completo | dast.md, mutacao.md, estabilidade.md |

## Regra
Teste que não cabe no tempo da etapa é movido para a etapa seguinte, com aviso no PR. Não é removido e não é ignorado.
