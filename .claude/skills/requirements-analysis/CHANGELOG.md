# Histórico da skill requirements-analysis

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.

- v1.1 (2026-12-04): ACAO-001 — leitura de seção repetida passa a considerar todas as ocorrências. Regressão: examples/test-secoes-repetidas.py (raiz do harness).
- v1.2 (2026-12-04): aprendizado 12 (acentos) e 7 (escopo com quebra de linha) aplicados em gap_check; ver docs/guardrails/aprendizados-da-avaliacao.md.
- v2.0 (2026-12-05): skill elevada a nível staff. Fronteira e não faz explícitos; cinco referências novas (elicitação, rastreabilidade, priorização, ISO/IEC/IEEE 29148, conflitos entre stakeholders); exemplo completo que passa no G0; teste reproduzível com 14 casos (examples/test-requirements.sh).

- v2.1 (2026-12-05): referências elevadas ao critério mínimo de profundidade (10 referências, cada uma com conteúdo verificável e citada no SKILL.md). Medido por scripts/refs_check.py.
