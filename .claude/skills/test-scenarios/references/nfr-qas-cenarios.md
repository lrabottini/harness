# Cenários a partir de QAS e SLO

A arquitetura define o cenário de qualidade (QAS) e a medição; a spec define o SLO. Esta skill transforma ambos em cenários com oráculo verificável. A execução (carga, injeção de falha) é da test-execution.

## Tipos de cenário de qualidade
| Tipo | Pergunta | Tipo de carga |
|---|---|---|
| Carga normal | O SLO se mantém na taxa de operação? | Taxa constante do QAS, duração de 10 a 20 minutos |
| Pico | O sistema se recupera de um aumento súbito? | Rampa até o pico declarado no QAS |
| Sustentação (soak) | Há degradação com o tempo (vazamento, fila crescendo)? | Carga moderada por horas |
| Estresse | Onde quebra e como quebra (degradação ou colapso)? | Rampa além do pico até a falha |
| Falha parcial | O SLO se mantém com uma dependência lenta ou fora? | Carga normal com falha injetada |
| Recuperação | Quanto tempo leva para voltar ao normal (RTO)? | Falha, remoção, medição do retorno |

## Oráculo a partir do SLO
O oráculo copia a medida do SLO sem alterar a meta:
- Latência: "p95 ≤ 800 ms em 3 execuções" (mesmo número do SLO).
- Disponibilidade: "99,9% das requisições válidas com sucesso na janela".
- Atualidade: "99% dos eventos disponíveis em até 60 s".
- Durabilidade: "0 perdas confirmadas na reconciliação".
- RTO e RPO: "retorno ao SLO em até 30 min" e "perda máxima de 5 min de dados".

## Condições que o cenário precisa declarar
Ambiente de paridade com volume de dados declarado; taxa e distribuição de requisições; duração e aquecimento; número de execuções; critério de descarte de execução inválida (ver `performance-evidence.md` da solution-architecture).

## Anti-padrões
- Medir em ambiente pequeno e reportar o resultado como se fosse de produção.
- Trocar o oráculo depois de ver o resultado.
- Medir só a média: o cenário precisa de p95 ou p99.
- Usar cenário de carga como teste funcional: o resultado não fica claro quando falha.
