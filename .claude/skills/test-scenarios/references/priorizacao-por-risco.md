# Priorização por risco e força do conjunto

Com tempo limitado, nem todo cenário roda primeiro, e nem toda regra merece a mesma profundidade. A prioridade vem do risco, não da ordem em que a spec foi escrita.

## Matriz de risco
Cada cenário recebe probabilidade (1 a 3) e impacto (1 a 3). O risco é o produto. A prioridade vem dele:
| Risco | Prioridade | Profundidade |
|---|---|---|
| 6 a 9 | P1 | Todas as técnicas aplicáveis; roda em todo commit ou PR |
| 3 a 4 | P2 | Técnicas principais; roda no pipeline completo |
| 1 a 2 | P3 | Amostragem; roda em janela noturna ou sob demanda |

**Probabilidade** sobe com complexidade da regra, quantidade de integrações, mudança recente e histórico de defeito.
**Impacto** sobe com dinheiro envolvido, dado pessoal, dano ao cliente, exposição regulatória e volume afetado.

## Regras
- Tudo que toca dado pessoal sensível ou menor é impacto 3.
- Tudo que envolve dinheiro, estoque ou status irreversível é impacto 3.
- Regra recém-alterada sobe um ponto de probabilidade durante a mudança.
- Prioridade é revisada quando um defeito escapa: o defeito vira regressão e o risco do cenário original sobe.

## Força do conjunto: teste de mutação
Cobertura diz o que foi executado. Mutação diz se o que foi executado detecta alteração. Uma ferramenta altera o código de propósito (troca `<` por `<=`, remove uma condição, troca um valor) e verifica se algum teste falha. Mutante sobrevivente é um teste fraco.

- Origem: DeMillo, Lipton e Sayward (1978).
- Ferramentas: PIT (Java), Stryker (JavaScript e .NET), mutmut (Python).
- Uso: opcional no G3, obrigatório para regras de risco 9 com cálculo. A meta é matar a maioria dos mutantes nas regras críticas; o número exato é definido pela equipe e registrado no schema.
- A mutação roda na execução (test-execution). Esta skill define quais regras entram.

## Exemplo
A regra "cancelar se o status for PAGO ou AGUARDANDO_SEPARACAO" tem probabilidade 2 (regra simples, mas recém-alterada, +1 = 3) e impacto 3 (estoque). Risco 9, P1. Os cenários de tabela de decisão e de transição vão para o pipeline de PR, e a regra entra no conjunto de mutação.
