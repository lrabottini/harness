# Teste de contrato orientado ao consumidor (Pact)

Ian Robinson e a equipe do Pact propuseram testar a integração entre serviços sem subir os dois ao mesmo tempo. O consumidor declara o que espera do provedor; o provedor verifica que cumpre essas expectativas.

## Fluxo
1. **Consumidor** escreve um teste que declara a requisição que faz e a resposta que espera. O teste gera um contrato (pacto).
2. O contrato é publicado num broker de contratos.
3. **Provedor** roda a verificação: reproduz cada requisição do pacto contra a implementação real e confere a resposta.
4. Falha do provedor bloqueia a publicação do provedor; mudança incompatível aparece antes de chegar à produção.

## Quando usar
- Dois serviços com equipes diferentes e ciclos de entrega independentes.
- Integração por API HTTP ou mensagem, quando o teste de ponta a ponta é caro e instável.

## Relação com o contrato da especificação
O contrato OpenAPI ou AsyncAPI descreve o provedor. O pacto descreve o uso real do consumidor. Os dois se complementam: o primeiro diz o que é possível; o segundo diz o que é usado, e quebra quando o uso real deixa de funcionar.

## Armadilhas
- Pacto que o consumidor escreve e nunca é verificado pelo provedor.
- Pacto amarrado a campo que o consumidor não usa: qualquer mudança quebra sem necessidade.
- Testar só o caminho feliz; os erros do contrato também são contrato.
