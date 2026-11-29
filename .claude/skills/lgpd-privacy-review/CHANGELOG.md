# Histórico da skill lgpd-privacy-review

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.

- v1.1 (2026-12-04): ACAO-006 — leitura de seção repetida passa a considerar todas as ocorrências. Regressão: examples/test-secoes-repetidas.py (raiz do harness).
- v1.2 (2026-12-04): aprendizados 3, 4 e 5 aplicados; caminhos de medição e evidência relativos à feature; fixtures copiadas por caso.
- v2.2 (2026-11-29): descrição reduzida de 943 para 674 caracteres (a descrição é carregada em toda sessão); seção Recuperação de falhas e registro de atrito via harness-feedback.
- v2.3 (2026-11-29): incidente passa a ser da skill incident-response (única dona do registro). privacy_check.py deixou de ler incidentes, o modelo templates/incidente-privacidade.md foi removido e a referência do art. 48 virou conhecimento com ponteiro; 2 casos de teste movidos para a incident-response.
