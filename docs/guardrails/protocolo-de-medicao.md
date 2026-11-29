# Protocolo de medição: qual medidor usar

Desempenho e estabilidade aparecem em quatro skills, cada uma com um medidor próprio. Eles respondem perguntas diferentes e **não são intercambiáveis**. Esta página diz quando usar cada um e com que parâmetros (os valores abaixo são os que os scripts aplicam).

| Pergunta | Skill e medidor | Parâmetros aplicados | Reprova quando |
|---|---|---|---|
| A arquitetura aguenta a carga e o SLO (p95) de um RNF? | `solution-architecture`, `perf_evidence_check.py` (prova PERF-xxx) | Pelo menos 3 repetições, 10 minutos por execução, aquecimento registrado, critério de p95 numérico | Variação entre execuções acima de 10% (CV do p95), poucas repetições ou duração curta |
| O código novo tem a complexidade que o contrato diz (O(n), O(n log n))? | `code-review`, `bigo_empirico.py` | Pelo menos 4 tamanhos de entrada, faixa de 8 vezes entre o menor e o maior, resíduo do ajuste até 0,15 | Modelo declarado não se ajusta, ou a medição é insuficiente (faixa estreita, ruído alto) |
| Este teste é estável ou intermitente? | `test-execution`, `repeat_runs.py` | Mesma seed, 3 execuções por padrão (configurável) | Resultado diferente entre execuções com a mesma seed |
| Os testes pegam defeitos de verdade? | `test-execution`, mutação | Mutação mínima de 80% (`harness.config.json`) | Sobreviventes sem decisão |

## Regras comuns
1. **Estimativa estática é hipótese; medição vence.** Para complexidade e capacidade, o número medido em ambiente de paridade manda.
2. **Ambiente de paridade.** Medição fora dele vale como indício, não como prova.
3. **Mediana e percentis, não média**, para tempos.
4. **Registre como foi medido** (ambiente, versão, parâmetros). Medição sem isso não se repete.
5. **Não misture protocolos**: um teste de carga não prova complexidade, e um ajuste de complexidade não prova capacidade.
