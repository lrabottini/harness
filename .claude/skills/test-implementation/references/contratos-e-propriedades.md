# Testes de contrato e de propriedade

## Contrato (consumidor-driven)
O consumidor declara o que usa do provedor. O provedor valida que cumpre essas expectativas.
- **Lado consumidor:** teste que registra a expectativa (requisição e resposta esperadas) e roda contra um dublê gerado a partir dela.
- **Lado provedor:** teste que reproduz as expectativas registradas contra o provedor real.
- **Ferramentas:** Pact e equivalentes; Schemathesis para gerar casos a partir de OpenAPI; buf breaking para Protobuf.
- Cada operação e mensagem do modelo canônico (02-spec) tem pelo menos um teste de contrato.
- Quebra de compatibilidade detectada aqui é bloqueante no PR.

## Propriedade
Um invariante verificado para entradas geradas. Use em regras com domínio amplo (saldo, arredondamento, ordenação, idempotência).
- **Gerador:** Hypothesis (Python), fast-check (JavaScript), FsCheck (.NET).
- **Seed:** registrada em cada execução, para reproduzir uma falha.
- **Contraexemplo:** quando a propriedade falha, o gerador reduz o caso ao menor exemplo. Esse exemplo vira teste de regressão com valores fixos.
- **Quantidade:** o número de casos gerados é configurável; mais casos no noturno, menos no PR.
- O cenário que pede a propriedade (`tecnica: propriedade`) vem da test-scenarios. Aqui se implementa.
