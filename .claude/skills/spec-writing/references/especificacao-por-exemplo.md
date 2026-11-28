# Especificação por exemplo (Specification by Example)

Gojko Adzic (*Specification by Example*) mostra que um exemplo concreto vale mais que uma frase abstrata: "o pedido pago de R$ 100 com 2 itens fica CANCELADO e devolve 2 itens ao estoque" elimina interpretações que "o pedido deve ser cancelável" deixa abertas.

## Como usar na especificação
- Cada RF tem pelo menos um exemplo feliz e um exemplo de erro com valores reais.
- Exemplo usa dados sintéticos e identificadores de teste (P-100, C-881), nunca dado real.
- Regra com exceção tem um exemplo para a regra e um para a exceção.
- O exemplo vira o cenário de teste (test-scenarios): o mesmo texto alimenta a especificação e a automação.

## Armadilhas
- Exemplo que cobre só o caminho feliz dá falsa segurança.
- Exemplo que contradiz a regra escrita: a regra é a fonte e o exemplo deve ser revisado junto.
- Exemplo demais: uma regra com vinte exemplos pede tabela de decisão (ver `tabelas-de-decisao-e-estados.md`).

Referências: Gojko Adzic (*Specification by Example*); Dan North (BDD, Given-When-Then).
