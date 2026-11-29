# Histórico da skill test-implementation

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.
- v1.2 (2026-12-04): aprendizados 2 e 13 aplicados; identificadores de cenário não contam como ticket no tests_check.

- v2.1 (2026-12-05): referências elevadas ao critério mínimo de profundidade (10 referências, cada uma com conteúdo verificável e citada no SKILL.md). Medido por scripts/refs_check.py.
- v2.2 (2026-11-29): seção Recuperação de falhas e registro de atrito via harness-feedback; conferido por scripts/skill_lint.py.
- v2.4 (2026-11-29): comandos neutros de sistema operacional (`python` em vez de `python3`/`py -3`), conferido por scripts/skill_lint.py. Os verificadores passam a forçar saída em UTF-8 (o console do Windows usa cp1252).
