# Métricas de incidente

As métricas mostram onde a detecção e a resposta falham. Servem ao processo e ao time, nunca à avaliação de pessoas.

## O que o harness calcula (`incident_check.py --metricas`)
| Métrica | Definição | Pergunta |
|---|---|---|
| Tempo de detecção | Do início do impacto à detecção | O monitoramento enxerga rápido? |
| Tempo de restauração | Do início do impacto à mitigação | A resposta é rápida? |
| Detecção por monitoramento | Proporção de incidentes detectados pelo monitoramento, e não por cliente ou colega | O alerta cobre o que quebra? |
| Por severidade e classe | Quantidade e mediana | Onde se concentram? |

## Cuidados
- **Use mediana e percentis, não média.** Tempos de incidente têm distribuição muito assimétrica: um incidente longo distorce a média. Análises publicadas por equipes de SRE apontam que médias de tempo de detecção e de restauração são medidas pouco confiáveis.
- **Poucos incidentes, poucos números.** Com poucos casos por severidade, leia como indício.
- **Definições variam.** O início do impacto costuma ser estimado depois. A métrica de restauração da pesquisa DORA mede a recuperação de falha em produção; a definição exata foi refinada ao longo dos anos, então confirme a versão vigente antes de comparar com benchmarks externos.
- **Relacione ao SLO.** Incidentes que consomem o orçamento de erro justificam priorizar confiabilidade sobre funcionalidade nova.
- **Nunca por pessoa.** Métrica individual estimula esconder incidente e demorar a declarar.

## Uso
Revisão mensal junto das métricas de fluxo do `sdlc-flow`: o tempo de restauração e a taxa de falha de mudança são as duas metades da estabilidade.
