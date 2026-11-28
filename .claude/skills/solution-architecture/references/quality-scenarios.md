# Cenários de qualidade (QAS)

A forma de entrada da análise de RNF. Cada RNF da análise de requisitos vira um ou mais cenários com seis partes. Sem as seis partes, o veredito fica preso ao texto do requisito.

| Parte | Pergunta | Exemplo |
|---|---|---|
| Fonte do estímulo | Quem ou o que provoca o evento? | Cliente web, parceiro via integração, job noturno |
| Estímulo | Qual evento ocorre? | 200 requisições por segundo na operação OP-001 |
| Artefato | Qual parte do sistema é afetada? | Serviço de pedidos e banco transacional |
| Ambiente | Em que condição ocorre? | Horário de pico, carga normal, falha parcial de um nó |
| Resposta | O que o sistema deve fazer? | Responder com sucesso e sem erro de sistema |
| Medida | Como verificamos? | p95 ≤ 800 ms, medido na chamada, janela de 30 dias |

## Formato no 03-architecture.md

```
QAS-001 · RNF-001 · latência de OP-001
- fonte: cliente web
- estímulo: 200 requisições por segundo
- artefato: serviço de pedidos e banco transacional
- ambiente: horário de pico, sem falha
- resposta: resposta com sucesso
- medida: p95 ≤ 800 ms, janela de 30 dias (SLO da spec)
```

## Regras
- A medida do QAS é a mesma do SLO da especificação. A arquitetura não pode mudar a meta; se a meta não é alcançável, abre CR para o dono do requisito.
- Um RNF pode ter mais de um QAS (um para carga normal, outro para pico e outro para falha parcial).
- O QAS é o ponto de partida da prova de performance: cada `PERF-xxx` referencia um QAS.
- Cenários de falha (dependência lenta, nó perdido, pico de dez vezes) entram como QAS separado quando o RNF de disponibilidade exige.
