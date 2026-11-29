# Histórico da skill sdlc-flow

Registro das mudanças em regras, métodos, conhecimento e processo desta skill, originadas de falhas (FAL) e ações (ACAO). Toda ação implementada tem entrada aqui com o seu ID.

## Entradas
- v0 (2026-11-28): versão inicial do harness, sem ações de retroalimentação.
- v1.1 (2026-12-04): orquestração revisada conforme aprendizados de processo (ler estado antes de editar, verificar arquivo gravado).
- v2.0 (2026-12-05): matriz de portões com verificador e evidência por portão; máquina de estados com retorno motivado; registro de decisões; CR e AR no fluxo; riscos aceitos com dono e prazo; limite de WIP; fechamento com lições; métricas DORA; flow_check.py. Teste: examples/test-flow.sh.
- v2.2 (2026-11-29): seção Recuperação de falhas e registro de atrito via harness-feedback; conferido por scripts/skill_lint.py.
- v2.3 (2026-11-29): o tipo de fluxo emergencial passa a ser conduzido pela skill incident-response; a métrica de tempo de restauração vem de incident_check.py --metricas.
