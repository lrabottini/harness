# Teste combinatório e pairwise

Quando um cenário depende de várias variáveis, testar todas as combinações cresce de forma exponencial. Estudos de falhas de software (Kuhn, Wallace e Gallo, NIST) mostram que a maioria dos defeitos é causada por interação de poucos fatores. Cobrir todos os pares de valores costuma pegar a maior parte delas com poucos casos.

## Pairwise (todos os pares)
Cada par de valores de duas variáveis aparece em pelo menos um caso de teste. Para quatro variáveis com três valores cada, são 81 combinações completas e cerca de 9 casos pairwise.

## Como aplicar
1. Liste as variáveis do cenário (papel, status do pedido, pagamento, canal, tamanho da entrada).
2. Liste os valores de cada variável, incluindo os de borda e de erro.
3. Gere os casos com uma ferramenta (PICT, de Microsoft; ACTS, do NIST; allpairspy) ou com a técnica de cobertura de pares.
4. Acrescente os casos de restrição que a ferramenta não conhece: combinações impossíveis são removidas com justificativa.
5. Cada caso gerado recebe oráculo concreto (ver `oraculos-de-teste.md`).

## Quando não usar
Quando há poucas variáveis (testar tudo é mais barato), ou quando uma combinação específica é regra de negócio conhecida: essa combinação entra explicitamente, fora da geração.

## Armadilhas
- Gerar casos sem oráculo: cobertura combinatória sem asserção é cobertura de execução, não de comportamento.
- Esquecer restrições: a ferramenta gera combinações que não existem no negócio.
- Usar pairwise para interação de três ou mais fatores sem aviso: o modelo pairwise não cobre trios.
