# PERF-001 · latência de OP-001

- id: PERF-001
- qas: QAS-001
- operacao: OP-001
- ambiente: paridade com produção: mesma versão de banco, índices, pool de conexões e volume de 50 milhões de linhas (escala declarada no CAP-001)
- commit: 3f9a1c2
- carga_req_s: 200
- duracao_min: 20
- aquecimento_min: 5
- repeticoes: 3
- criterio_p95_ms: 800
- baseline: versão atual (commit 9b0e7d4), mesma carga, mesmo ambiente

| execucao | p95_ms | p99_ms | erro_pct |
|---|---|---|---|
| 1 | 712 | 980 | 0.2 |
| 2 | 735 | 1010 | 0.1 |
| 3 | 690 | 955 | 0.3 |
