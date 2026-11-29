# Histórico da skill security-testing

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.

- v1.1 (2026-12-04): ACAO-005 — leitura de seção repetida passa a considerar todas as ocorrências. Regressão: examples/test-secoes-repetidas.py (raiz do harness).
- v1.2 (2026-12-04): aprendizados 3, 8 e 9 aplicados; IDs com prefixo explícito; regra de recusa só para ameaças de execução; catálogo regerado após mudança de ameaça.
- v2.2 (2026-11-29): passa a ser a única dona da segurança dinâmica (DAST); seção Recuperação de falhas e registro de atrito via harness-feedback.
