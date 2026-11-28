# WIP e fluxo (Kanban)

Limite de trabalho em andamento (WIP) é a alavanca mais eficiente de fluxo. A Lei de Little relaciona as três medidas: lead time médio = WIP médio ÷ throughput médio. Mantido o throughput, aumentar o WIP aumenta o lead time.

## Aplicação
- Limite por etapa: revisão, aprovação e implementação têm limites próprios (ver `schema/flow-rules.json`).
- Sistema puxado: só se puxa nova demanda quando uma etapa tem vaga.
- Itens parados em fila de revisão são o primeiro gargalo a olhar: o flow_check.py alerta quando o limite é ultrapassado.

## Métricas
- WIP por etapa (instantâneo).
- Idade dos itens em andamento (itens velhos são sinal de bloqueio).
- Throughput semanal (entregas concluídas).

Referência: David Anderson, *Kanban*, e a Lei de Little (John Little, 1961).
