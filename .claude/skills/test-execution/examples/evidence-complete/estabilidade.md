# Estabilidade
- comando: dotnet test
- execuções: 3
- seed: 7
- códigos de saída: 0, 1, 0
- taxa_verde_primeira: 66.7
- testes_instaveis: 1
- testes_sempre_falhando: 0

| teste | execuções | falhas | estado |
|---|---|---|---|
| tests.unitarios.test_regras::test_cancela_pago | 3 | 0 | estável |
| tests.unitarios.test_regras::test_recusa_enviado | 3 | 0 | estável |
| tests.unitarios.test_regras::test_transicao | 3 | 1 | quarentena TKT-1, prazo 2026-12-20 |
