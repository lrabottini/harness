# Contrato de complexidade

Cada função alterada que está em caminho de custo (laço sobre dados, consulta, ordenação, recursão, processamento de lote) declara sua complexidade em `evidence/complexidade.md`. A declaração é o contrato entre o autor, a revisão e o teste de carga.

## Campos
| Campo | O que é |
|---|---|
| Função | Nome exato da função no código |
| Arquivo | Caminho do arquivo |
| Esperada | Classe no pior caso ou no caso que o SLO cobre (O(1) a O(n³)) |
| Caminho quente | sim se a função está no caminho de uma operação com SLO de latência |
| Validação | `estática` (só análise) ou `empirica: caminho/do/medicao.csv` |

## Regras
- **Caminho quente declarado sim** exige validação empírica. Estática sozinha não fecha caminho quente.
- **Função não quente** pode ser declarada só com a estática.
- **Declaração ilegível é bloqueante** mesmo se a função não foi alterada: contrato inválido não serve de critério.
- **Mudança que aumenta a classe** (por exemplo, de O(n) para O(n²)) é mudança de contrato: exige atualização da declaração com justificativa, e revisão de arquitetura se a função estiver no caminho quente.
- **O n de referência** deve estar escrito quando a classe depende de mais de uma entrada (O(m·n)).

## Exemplo
```
| Função | Arquivo | Esperada | Caminho quente | Validação |
|---|---|---|---|---|
| pode_cancelar | src/pedidos/cancelamento.py | O(1) | não | estática |
| cancelar_lista | src/pedidos/cancelamento.py | O(n), n = itens do pedido | sim | empirica: evidence/complexidade/linear.csv |
```
