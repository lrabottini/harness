# Metas de RNF como SLI e SLO

A meta vem do requisito (01) e a arquitetura decide como atendê-la (03). A spec define a medição: o que é medido (SLI), a meta (SLO) e a janela.

| Categoria | SLI (o que medir) | Exemplo de SLO |
|---|---|---|
| Latência | Percentil de tempo de resposta de uma operação, medido no ponto declarado | p95 ≤ 800 ms, por 30 dias, medido na chamada da operação OP-001 |
| Disponibilidade | Proporção de requisições válidas atendidas com sucesso | ≥ 99,9% no mês, excluindo manutenção programada anunciada |
| Vazão | Operações concluídas por unidade de tempo sob carga declarada | ≥ 200 operações/s com entrada de 50 clientes simultâneos |
| Atualidade | Tempo entre o evento de negócio e sua disponibilidade para consumo | ≥ 99% dos eventos em até 60 s |
| Durabilidade e integridade | Proporção de registros confirmados que permanecem íntegros | 0 perdas confirmadas, verificadas por reconciliação diária |
| Recuperação | Tempo até restabelecer o serviço e perda máxima de dados | RTO ≤ 30 min, RPO ≤ 5 min |
| Erro | Proporção de respostas de erro por causa do sistema (não do cliente) | ≤ 0,5% em janela de 5 min |
| Observabilidade | Cobertura de logs, métricas e traces nas operações críticas | 100% das operações OP-xxx com métrica e trace |

## Regras
- Todo SLO tem a condição de medição (carga, ambiente, janela, exclusões). Sem ela, a meta não é verificável.
- A medição não pode expor PII. Métricas usam identificadores opacos.
- Se o requisito não traz número, a spec não inventa um. Vira `DA-xxx` pendente para o decisor do requisito, e a arquitetura não pode decidir a meta.
