# Técnicas de projeto de teste

Cada técnica tem um propósito, uma forma de aplicar e um exemplo sobre a especificação do cancelamento de pedido (PAG-231). A técnica fica explícita no campo `tecnica` do cenário, para que a revisão possa questionar por que o caso existe.

## Partição de equivalência (`particao`)
Divide o domínio de uma entrada em classes que o sistema trata igualmente. Testa-se uma amostra de cada classe.
- Exemplo: identificador de pedido. Classes: válido (formato correto e existente), inexistente, de outro cliente, vazio, com caracteres inválidos.

## Análise de valor-limite (`valor-limite`)
Erros se concentram nas fronteiras. Testa-se logo abaixo, no limite e logo acima.
- Exemplo: identificador de 20 caracteres (limite). Testes: 19 e 20 aceitos; 21 rejeitado.
- Exemplo: janela de 24 horas. Testes: 23h59 aceito; 24h00 no limite (regra da spec); 24h01 recusado. Relógio sempre injetado.

## Tabela de decisão (`tabela-decisao`)
Combinações de condições e ações. Cada coluna é uma regra; regra sem coluna é lacuna, e coluna duplicada é contradição.
| Condição | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Status PAGO ou AGUARDANDO_SEPARACAO | sim | sim | não | não |
| Dentro da janela | — | — | sim | não |
| Ação | cancela | cancela | recusa PED-409 | recusa PED-409 |

## Transição de estados (`transicao-estado`)
Cada transição válida tem um cenário positivo. Cada par (estado, ação) proibido tem um cenário negativo. A tabela de transição deve cobrir todos os pares, não só os válidos.
- Exemplo: PAGO → CANCELADO (válida); ENVIADO → CANCELADO (proibida, recusada).

## Pares (`pares`)
Quando há muitas combinações de parâmetros, testar todos os pares de valores cobre a maioria dos defeitos de interação com poucos casos. Ferramentas: PICT, allpairs. Não substitui a tabela de decisão nas regras críticas.

## Teste de erro declarado (`erro-condicao`)
Cada código de erro do contrato tem um cenário que o provoca na condição declarada e confere o código e o efeito. É o teste mais barato e mais esquecido.

## Teste de duplicidade e idempotência (`duplicidade`)
Repetir a operação ou entregar a mensagem duas vezes e provar que o efeito ocorre uma vez. Obrigatório para operação idempotente e para mensagem com entrega pelo menos uma vez.

## Teste de ordem (`ordem`)
Entregar mensagens fora de ordem e verificar a regra de ordenação declarada.

## Teste de concorrência (`concorrencia`)
Requisições simultâneas sobre o mesmo recurso. Verifica invariantes como "uma transição apenas" e "saldo ajustado uma vez". Requer execução repetida, porque a concorrência é probabilística.

## Teste de falha de dependência (`falha-dependencia`)
Forçar timeout, erro e resposta malformada em dependências. Verifica retentativa, limite, destino da mensagem e alerta.

## Teste de propriedade (`propriedade`)
Afirma um invariante para entradas geradas aleatoriamente com seed registrada. Use em regras com domínio amplo: cálculo, arredondamento, saldo, ordenação.
- Exemplo: para qualquer conjunto de pedidos, o saldo final é o inicial menos a soma dos cancelamentos.
- Ferramentas: Hypothesis (Python), fast-check (JavaScript), FsCheck (.NET), QuickCheck (Haskell, referência de origem).
- Quando a propriedade falha, o gerador reduz o caso a um contraexemplo mínimo, que vira um teste de regressão de exemplo fixo.

## Teste de abuso (`abuso`)
Tentativa deliberada de burlar uma regra: acesso a recurso de outro usuário, parâmetro manipulado, ação fora de ordem. Origem: matriz de autorização e OWASP WSTG.

## Teste de fluxo (`fluxo`)
Jornada de uso de ponta a ponta de um caso de uso. Usar só para o caminho crítico (ver níveis).

## Teste de carga (`carga`)
Carga conforme QAS e medida conforme SLO. A execução é de test-execution; o cenário define carga, duração, oráculo e critério.

## Teste de contrato (`contrato`)
Verifica que o lado consumidor e o lado provedor concordam com o formato e o comportamento acordados. Ferramentas: Pact, Schemathesis (a partir de OpenAPI), buf breaking.

## Teste de regressão (`regressao`)
Caso que reproduz um defeito já corrigido. Nasce de um bug real e falha antes da correção.

## Teste exploratório (`exploratorio`)
Sessão com missão, área, duração e registro. Ver `references/exploratorio.md`.

## Adivinhação de erro (error guessing)
Não é técnica formal, mas é útil: listar os defeitos prováveis (campo vazio, zero, nulo, negativo, unicode, fuso horário, duplo clique) e transformar em casos. Quando usada, o caso indica `particao` ou `erro-condicao` e não "adivinhação".

## Escolha de técnica por tipo de origem
| Origem na spec | Técnicas obrigatórias ou esperadas |
|---|---|
| RF com regra | tabela-decisao, valor-limite, particao |
| RN com faixa numérica | valor-limite, propriedade |
| OP com erro declarado | erro-condicao, abuso (se houver autorização) |
| OP idempotente | duplicidade |
| OP com entrada limitada | valor-limite |
| MSG com entrega pelo menos uma vez | duplicidade |
| MSG com tratamento de falha | falha-dependencia |
| MSG com ordenação | ordem |
| Estados | transicao-estado (válidas e proibidas) |
| Matriz de autorização | abuso, tabela-decisao |
| Dado pessoal | particao (mascaramento) |
| SLO | carga |
| QAS | carga, falha-dependencia |
