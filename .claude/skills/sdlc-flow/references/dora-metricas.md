# Métricas DORA

Forsgren, Humble e Kim (*Accelerate*) identificaram quatro métricas de desempenho de entrega. Mapeamento para os dados do harness:

| Métrica DORA | Definição | Fonte no harness |
|---|---|---|
| Frequência de deploy | Quantas vezes entrega em produção | Entregas G7 por período (STATUS de cada feature) |
| Lead time para mudança | Do commit (ou da demanda) até produção | Data de G0 até data de G7 (flow_check.py) |
| Taxa de falha de mudança | Percentual de mudanças que causam incidente ou retorno | Retornos e FAL com detecção em produção |
| Tempo de restauração | Quanto leva para restaurar após falha | `incident_check.py --metricas` (incident-response), a partir dos incidentes registrados |

## Leitura
Desempenho alto combina velocidade e estabilidade: entrega frequente com baixa taxa de falha. Melhorar velocidade à custa de falha não é melhoria.

## Cuidado
Métrica de equipe, não de pessoa. Métrica por indivíduo estimula comportamento que destrói o valor que mede.
