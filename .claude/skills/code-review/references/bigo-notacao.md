# Notação Big O: o que mede, o que não mede

Big O descreve como o custo cresce quando a entrada cresce, no caso que importa. Não é tempo em segundos, não considera constantes e não diz nada sobre entradas pequenas. É a ferramenta para decidir se uma solução escala, não se ela é rápida.

## Classes que a revisão usa
| Classe | Exemplo típico | Quando aparece |
|---|---|---|
| O(1) | Acesso por chave em dicionário (médio) | Operação fixa independente de n |
| O(log n) | Busca binária; árvore balanceada; índice B-tree | Divide o problema pela metade a cada passo |
| O(n) | Varredura de uma lista; soma de elementos | Um passo por elemento |
| O(n log n) | Ordenação eficiente (merge sort, quicksort médio) | Ordenar ou dividir e conquistar |
| O(n²) | Dois laços aninhados sobre a mesma entrada | Comparar todos com todos |
| O(n² log n) | Ordenação dentro de laço aninhado | Frequentemente escondido |
| O(n³) | Três laços aninhados; busca linear dentro de laço duplo | Produto cartesiano de coleções |
| O(2^n) | Recursão com duas chamadas próprias sem memória | Subproblemas repetidos |

## Custo de operações comuns (caso médio, a menos que indicado)
| Operação | Custo | Observação |
|---|---|---|
| Lista: acesso por índice | O(1) | |
| Lista: `Contains`, `IndexOf`, `in` | O(n) | Dentro de laço, multiplica |
| Dicionário ou conjunto: busca | O(1) médio, O(n) pior caso | Colisões de hash no pior caso |
| Inserção no início de lista | O(n) | Usar fila ou deque |
| Ordenação | O(n log n) | Ordenar dentro de laço muda a classe |
| Concatenação de string em laço | O(n²) total | Usar builder |
| Consulta ao banco por item | O(1) por chamada, O(n) no total | N+1: latência multiplicada pela rede |
| Índice B-tree no banco | O(log n) | Sem índice, varredura O(n) |

## Como ler a notação
- O que cresce é o **tamanho da entrada** (n). Declare qual é: número de pedidos, de itens, de clientes.
- Se há duas entradas (m e n), a classe é O(m·n), não O(n²). Declare as duas.
- Constante não entra: O(2n) é O(n). Mas constante grande importa na prática: O(n) com 500 ms por item é pior que O(n log n) com 2 ms.
- Melhor, médio e pior caso são diferentes. Declare o caso que o SLO cobre (geralmente o caso médio ou o pior, conforme o QAS).

## Relação com o SLO
Complexidade declarada é um contrato de custo em função de n. O QAS da arquitetura fixa o n máximo esperado; com isso, O(n²) e n = 10 mil vira um número que pode ser testado contra o SLO.
