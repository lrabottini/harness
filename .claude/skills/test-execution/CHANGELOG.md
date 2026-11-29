# Histórico da skill test-execution

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.
- v1.2 (2026-12-04): aprendizados 6, 7 e 14 aplicados; afirmação de sucesso no plural verificada; execução verde exige código zero e relatório sem falha.
- v2.2 (2026-11-29): DAST removido desta skill (fonte única é o security-testing, G6), por duplicar a verificação e poder gerar vereditos contraditórios; execution_check sem a checagem de dast.md, teste com 17 casos. Seção Recuperação de falhas e registro de atrito via harness-feedback.
- v2.4 (2026-11-29): comandos neutros de sistema operacional (`python` em vez de `python3`/`py -3`), conferido por scripts/skill_lint.py. Os verificadores passam a forçar saída em UTF-8 (o console do Windows usa cp1252).
