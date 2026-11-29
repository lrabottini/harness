# Histórico da skill feature-development

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.
- v1.2 (2026-12-04): aprendizado 10 (captura vazia em duas linhas) aplicado; sugestões da revisão são consumidas pelo dev_check (pendente bloqueia bloqueador/alto; implementada exige commit; recusada exige motivo).
- v2.2 (2026-11-29): seção Recuperação de falhas e registro de atrito via harness-feedback; conferido por scripts/skill_lint.py.
- v2.4 (2026-11-29): comandos neutros de sistema operacional (`python` em vez de `python3`/`py -3`), conferido por scripts/skill_lint.py. Os verificadores passam a forçar saída em UTF-8 (o console do Windows usa cp1252).
