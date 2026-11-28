# Máquina de estados da feature

Estados: demanda → requisitos → especificação → arquitetura → cenários → testes red → implementação → segurança e privacidade → revisão → entrega → entregue. Estado especial: retornado (volta a um estado anterior com motivo).

## Transições válidas
- Avanço: somente para o próximo estado, com o portão atual aprovado.
- Retorno: de qualquer estado para um anterior, com entrada `retorno` no registro (motivo e fase de destino).
- Bloqueio: a feature pode ficar parada em um estado com divergência aberta ou CR/AR pendente, sem avançar.

## Transições proibidas
- Pular estado sem exceção registrada.
- Avançar com portão vermelho ou sem evidência.
- Iniciar implementação sem G0, G1 e G2 aprovados.
- Entregar (G7) sem fechamento completo.
- Voltar sem motivo. Retorno sem motivo é volta silenciosa.

## Estados e artefatos
Cada estado tem artefato de saída (01 a 06, evidências, código). Artefato de estado posterior existindo com portão anterior pendente indica trabalho fora de ordem: o flow_check.py bloqueia.

## Quando a máquina trava
Trava é estado normal quando há decisão humana pendente. Trava sem decisão registrada por mais de um prazo combinado é sinal de bloqueio a escalar.
