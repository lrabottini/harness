# Modelo de capacidade (antes de medir)

Estimar antes de testar. Se a conta mostra que a meta exige um recurso impossível, não adianta medir a stack atual; o veredito pode ser `trocar` com base na estimativa, mas a prova continua obrigatória para a decisão final.

## Ferramentas conceituais

| Conceito | Fórmula ou regra | Uso |
|---|---|---|
| Lei de Little | L = λ × W | Concorrência média = taxa de chegada × tempo de permanência. Dimensiona conexões, threads e workers |
| Utilização | ρ = λ / μ | Fração da capacidade ocupada. Acima de 70–80% a latência de cauda cresce rápido |
| Lei de Amdahl | S(n) = 1 / (s + (1 − s) / n) | Ganho máximo ao paralelizar, onde s é a fração serial. Mostra quando mais núcleos não ajudam |
| Latência de cauda | p95 e p99 | Média não basta. Um serviço com média de 100 ms pode ter p99 de 3 s |
| Amplificação de cauda | Uma requisição que chama N serviços herda a cauda do pior | Limita o número de chamadas síncronas em cadeia |
| Método USE | Utilização, Saturação, Erros, por recurso | Diagnóstico de CPU, memória, disco, rede, conexões |
| Método RED | Taxa, Erros, Duração, por serviço | Diagnóstico de cada operação exposta |

## Procedimento
1. Declare as entradas com origem: taxa de pico (do QAS), tempo de serviço medido ou estimado, custo por recurso, folga desejada (padrão: utilização alvo de 70%).
2. Calcule a concorrência com Little. Compare com o pool de conexões e de threads disponível.
3. Calcule o número de nós necessários com a utilização alvo.
4. Se a stack é paralela, estime o ganho máximo com Amdahl usando a fração serial medida (não suposta).
5. Registre o resultado em `CAP-xxx` com premissas. Se a conta não fecha com a stack atual, o veredito deixa de ser `atende` e passa a exigir otimização ou troca com prova.

Ferramenta: `python3 .claude/skills/solution-architecture/scripts/capacity_model.py --rate 200 --latency-ms 150 --cores 8 --target-util 0.7 --serial 0.1`

## Limites
Modelo de primeira ordem. Não captura contenção de lock, saturação de I/O compartilhado, GC ou filas internas de bibliotecas. Por isso a prova de performance continua obrigatória.
