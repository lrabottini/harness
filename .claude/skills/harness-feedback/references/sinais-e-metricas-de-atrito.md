# Sinais e métricas de atrito

O objetivo das métricas é achar onde o harness machuca, e não medir quem registra. Todas são por skill ou por componente, nunca por pessoa.

## Métricas
| Métrica | Pergunta que responde | Leitura |
|---|---|---|
| Papercuts abertos por skill | Onde o atrito se acumula? | Skill no topo recebe revisão da regra e dos exemplos |
| Tempo até a triagem | A triagem acontece? | Mediana acima de 7 dias desmotiva o registro |
| Papercuts por componente | O problema é de verificador, de hook ou de documentação? | Concentração em verificador pede mais testes de regressão |
| Taxa de promoção a FAL | O sinal vira melhoria? | Taxa zero por meses indica triagem que não decide |
| Reincidência após resolvida | A correção atacou a causa? | Reincidência alta indica correção de sintoma |

## Combinação com o uso
O relatório de uso (`scripts/skill_usage_report.py`) mostra quais skills são carregadas e se o verificador roda depois. Skill muito usada com muitos papercuts é prioridade; skill sem uso e sem papercut pode estar morta ou não estar sendo acionada, o que um eval de trajetória confirma.

## Cuidado
Contar papercuts por pessoa estimula silêncio ou volume sem valor. Use as métricas para decidir o que melhorar no harness, e nunca para comparar pessoas.
