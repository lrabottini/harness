# Cadeia de ataque

Dois achados médios no mesmo caminho podem formar um crítico. Um atacante não explora itens isolados: encadeia. A análise por item subestima o risco.

## Como o harness detecta
A triagem agrupa achados abertos de média ou alta por componente (primeiros dois níveis do caminho do arquivo). Quando um grupo tem pelo menos dois achados e alguma categoria de acesso ou dado (autorização, autenticação, injeção, segredo, XSS, LGPD), abre uma cadeia `CH-NN`.

## O que a cadeia exige
1. Descrever o caminho de ataque em passos: ponto de entrada, o que cada achado permite, o resultado final.
2. Avaliar a severidade do caminho inteiro, não de cada item. O caminho pode ser crítico mesmo que os itens sejam médios.
3. Corrigir o elo mais barato que quebra o caminho inteiro, e registrar a decisão.
4. Documentar a cadeia no registro, com os IDs das VULN.

## Modelo de caminho
```
CH-01 · src/pedidos
1. entrada: endpoint de cancelamento sem verificação de dono (VULN-004)
2. o atacante altera o identificador do pedido (VULN-005: parâmetro sem validação)
3. resultado: cancelamento de pedido de outro cliente com registro de log do cliente exposto (VULN-006)
Severidade do caminho: crítica (decisão do security-testing)
Elo de corte: verificação de dono no servidor (corrige 1 e 2)
```
