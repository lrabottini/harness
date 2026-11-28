# Complexidade declarada — TKT-1-demo
Declarações de custo das funções alteradas, com o tamanho de entrada considerado. A estimativa estática é conferida contra estas linhas; a validação empírica usa medições de paridade.

| Função | Arquivo | Esperada | Caminho quente | Validação |
|---|---|---|---|---|
| pode_cancelar | src/pedidos/cancelamento.py | O(1) | não | estática |
| cancelar_lista | src/pedidos/cancelamento.py | O(n) | sim | empirica: evidence/complexidade/linear.csv |
