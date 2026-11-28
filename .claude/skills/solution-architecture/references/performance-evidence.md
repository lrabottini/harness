# Protocolo de evidência de performance

Sem prova não há troca de componente. Este protocolo define o que conta como prova. O arquivo fica em `docs/specs/<feature>/evidence/perf/PERF-xxx.md` e é verificado por `perf_evidence_check.py`.

## Requisitos mínimos da prova
- **Ambiente de paridade:** mesma versão de runtime, banco, índices e configuração de produção (ou escala proporcional declarada). Ambiente de desenvolvimento não serve como prova final.
- **Carga realista:** taxa e perfil de requisições do QAS, com dados de volume compatível com a meta (tabela populada no tamanho esperado).
- **Aquecimento:** descarte do início (mínimo de 1 minuto ou o tempo de estabilizar caches).
- **Duração:** mínimo de 10 minutos por execução em regime estável.
- **Repetições:** mínimo de 3 execuções independentes. Variância entre elas é medida.
- **Percentis:** p95 e p99 por execução. Média não entra como critério.
- **Erro:** taxa de erro registrada. Medição com erro acima de 1% não é válida.
- **Versão:** commit ou versão do artefato medido.
- **Critério de aceite:** definido antes da execução e ligado ao SLO.

## Critérios de validade
- Coeficiente de variação do p95 entre execuções ≤ 10%. Acima disso, a medição é instável e precisa ser repetida ou explicada.
- Média dos p95 ≤ critério de aceite.
- Taxa de erro ≤ 1% em todas as execuções.
- Medição do estado atual (baseline) feita no mesmo ambiente, para comparar a melhoria ou a troca com número, não com impressão.

## Armadilhas
- Testar só o caminho feliz de um componente isolado; o gargalo está na integração.
- Usar dados pequenos e concluir que o banco é rápido.
- Comparar baseline e candidato em máquinas diferentes.
- Trocar o critério depois de ver o resultado.
- Aceitar a média de duas execuções como prova.

## Formato do arquivo
Veja `examples/PERF-001.exemplo.md`.
