# Rastreabilidade de requisitos

Rastreabilidade é a capacidade de seguir um requisito em todas as direções: da origem (fonte, necessidade de negócio) até o teste e o código, e de volta. Wiegers e Beatty (*Software Requirements*) tratam a matriz de rastreabilidade como o instrumento que permite avaliar o impacto de uma mudança.

## Direções
- **Para trás:** cada requisito aponta para a fonte (SRC-xx) e para a necessidade que o originou.
- **Para frente:** cada requisito aponta para a especificação (RN, OP, MSG), o cenário de teste (CEN), o código e o teste implementado.
- **Entre requisitos:** dependência, conflito, refinamento.

## No harness
O campo `origem` liga o requisito à fonte. A especificação e os cenários herdam o rastreio. O `check-traceability.py` do harness confere os IDs entre as fases. Requisito sem origem ou com origem inexistente é bloqueante no `gap_check.py`.

## Análise de impacto
Mudou uma fonte? A matriz mostra quais requisitos, regras, cenários e testes precisam ser revisitados. Sem a matriz, a análise de impacto depende da memória de quem trabalhou na feature.

## Armadilhas
- Rastreio de papel sem atualização: a matriz vira documento morto depois da primeira mudança.
- Ligar tudo a tudo: rastreio que não distingue o que é relevante não ajuda na análise.
