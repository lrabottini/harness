# Histórico da skill product-technical-docs

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.
- v1.1 (2026-12-04): sem falha registrada nesta rodada; revisado conforme aprendizados de padrões gerais.
- v2.0 (2026-12-05): skill elevada a nível staff. Verificador docs_check.py (texto contra código real: flags, variáveis de ambiente, operações do contrato, links, diagramas, segredos, PII, datas relativas, changelog e runbook); 11 referências (Diátaxis, docs-as-code, Keep a Changelog e SemVer, release notes para negócio, runbook SRE, contratos, ADR, C4 e Mermaid, 12 fatores, verificação); modelos de resumo e runbook; exemplos completo e incompleto; teste reproduzível com 14 casos (examples/test-docs.sh).
- v2.2 (2026-11-29): seção Recuperação de falhas e registro de atrito via harness-feedback; conferido por scripts/skill_lint.py.
