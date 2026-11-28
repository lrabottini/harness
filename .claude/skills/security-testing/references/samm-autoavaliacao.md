# OWASP SAMM: autoavaliação de maturidade

SAMM mede a maturidade de segurança no ciclo de desenvolvimento em funções (governança, desenho, implementação, verificação, operação) e níveis. Não é uma nota de projeto: é uma medida da equipe.

## Uso no harness
Autoavaliação trimestral da equipe, em `docs/security/samm.md`, com uma linha por prática e o nível atual e o alvo:

| Função | Prática | Nível atual | Alvo | Evidência |
|---|---|---|---|---|
| Verificação | Testes de segurança | 1 | 2 | catálogo e execução de abuso |
| Desenho | Modelagem de ameaças | 1 | 2 | 05-security.md com AMEA-xxx |
| Implementação | Gestão de segredos | 1 | 2 | rotação registrada |
| Operação | Gestão de incidentes | 0 | 1 | runbook de incidente |

## Regra
O alvo é definido pelo tech lead e a evolução é acompanhada no retroalimentação: uma prática com nível abaixo do alvo por dois trimestres vira ação na fase responsável.
