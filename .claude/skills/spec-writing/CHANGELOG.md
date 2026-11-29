# Histórico da skill spec-writing

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.

- v1.1 (2026-12-04): ACAO-002 — leitura de seção repetida passa a considerar todas as ocorrências. Regressão: examples/test-secoes-repetidas.py (raiz do harness).
- v1.2 (2026-12-04): aprendizado 1 e 12 aplicados em spec_check; RNF com número no próprio identificador não conta como métrica (identificador removido antes da checagem).
- v2.0 (2026-12-05): skill elevada a nível staff. Cinco referências novas (especificação por exemplo, RFC 2119 e 8174, contratos com pré e pós-condições, tabelas de decisão e estados, versionamento de contrato). Teste reproduzível com 14 casos (examples/test-spec.sh). Correção: a janela de análise do critério de aceite considera só o próprio item, e não os vizinhos.

- v2.1 (2026-12-05): referências elevadas ao critério mínimo de profundidade (10 referências, cada uma com conteúdo verificável e citada no SKILL.md). Medido por scripts/refs_check.py.
- v2.2 (2026-11-29): seção Recuperação de falhas e registro de atrito via harness-feedback; conferido por scripts/skill_lint.py.
- v2.4 (2026-11-29): comandos neutros de sistema operacional (`python` em vez de `python3`/`py -3`), conferido por scripts/skill_lint.py. Os verificadores passam a forçar saída em UTF-8 (o console do Windows usa cp1252).
