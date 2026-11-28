# SLO de estabilidade dos testes

A suíte é um serviço: o time depende dela para decidir se o código está pronto. Por isso ela tem objetivos de confiabilidade, como qualquer serviço (Google SRE).

## Indicadores (SLI)
- **Taxa de verde na primeira tentativa:** execuções completas sem falha / execuções totais. Medido pelo `repeat_runs.py` e pelo histórico do pipeline.
- **Testes instáveis em aberto:** quantidade de testes em quarentena.
- **Idade da quarentena:** dias desde a entrada do teste em quarentena.
- **Tempo de feedback:** duração da etapa de PR.

## Objetivos (SLO), padrões do harness
| Indicador | Objetivo | Ação quando não cumpre |
|---|---|---|
| Verde na primeira tentativa | ≥ 98% (`estabilidade_primeira_min`) | Revisar os testes mais instáveis |
| Quarentena | no máximo 14 dias | Corrigir ou remover com decisão do dono |
| Feedback de PR | até 15 minutos | Mover o lento para merge (ver `execucao-por-nivel.md`) |

## Orçamento de instabilidade
Quando o orçamento se esgota, o time para de criar funcionalidade nova até a suíte voltar ao objetivo. A decisão é do tech lead, registrada no STATUS.
