# Revisão REVISAO-002 — TKT-1-demo
- autor: Dev A
- revisor: Dev A
- veredito: APROVADO
- tempo_min: 5
- linhas_revisadas: 500

## Achados
- [alto] src/pedidos/cancelamento.py:3 — consulta de estorno sem tratamento de falha
- [importante] src/pedidos/cancelamento.py:9 — nome pouco claro
- [médio] src/pedidos/cancelamento.py:12 — bloqueio assíncrono sem justificativa (REV-004). correção: usar await.
