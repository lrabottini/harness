# Revisão REVISAO-001 — TKT-1-demo
- autor: Dev A (feature-development)
- revisor: Tech lead B (staff)
- veredito: APROVADO COM RESSALVAS
- tempo_min: 45
- linhas_revisadas: 120
- data: 2026-12-03

## Contexto lido antes da revisão
Spec (02 seções 3 e 5), arquitetura (03, premissas PRE-001), cenários (04, CEN-001 a CEN-004), execução (execucao.md).

## Achados
- [alto] src/pedidos/cancelamento.py:3 — regra de janela de boleto escrita sem o nome da constante (REV-002). correção: usar PRAZO_BOLETO_HORAS também no teste. origem: test-implementation. resolvido em 2026-12-03.
- [médio] src/pedidos/cancelamento.py:6 — horas_desde_envio chega sem validação de negativo (REV-001). correção: rejeitar valor negativo com erro tipado. origem: feature-development.
- [sugestão] tests/unitarios/test_cancelamento.py:4 — nomes de teste podem citar a regra da spec (REV-003). correção: opcional.
- [elogio] src/pedidos/cancelamento.py:1 — constante nomeada e rastreável à spec.

## Não revisado
Migrações (fora do diff desta fatia). Performance: não aplicável, sem caminho quente novo.
