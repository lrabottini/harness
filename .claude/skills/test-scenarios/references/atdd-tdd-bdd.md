# ATDD, BDD e TDD: onde cada prática entra

Os três ciclos respondem a perguntas diferentes e se encaixam em camadas. Esta skill produz a camada de **aceitação e de exemplos**; a `test-implementation` produz a camada de **código de teste**, guiada por TDD.

## Mapa de camadas

| Prática | Pergunta que responde | Artefato | Quem escreve | Quem valida |
|---|---|---|---|---|
| ATDD (Acceptance Test-Driven Development) | O sistema faz o que o negócio pediu? | Cenários de aceitação (CEN com origem em RF/OP/MSG) | test-scenarios, com PO e QA | PO no G1 e no G3 |
| BDD (Behaviour-Driven Development) | Qual é o comportamento, em linguagem de negócio? | Dado · Quando · Então com valores | test-scenarios | PO e QA em conversa |
| TDD (Test-Driven Development) | O código faz o que este teste exige, e nada além? | Testes unitários e de integração vermelhos antes do código | test-implementation, a partir da lista de testes derivada dos CEN | pares, CI |
| Teste de contrato | Dois lados concordam com o mesmo contrato? | Expectativas do consumidor e verificação no provedor | test-scenarios (casos), test-implementation (código) | times consumidor e provedor |

Regra de fronteira: **cenário não é código de teste**. O cenário diz o comportamento e o oráculo; o teste implementa a verificação.

## ATDD na prática: o fluxo que alimenta esta skill
1. **Descoberta (Example Mapping).** PO, dev e QA (os "três amigos", de Bill Wake) reúnem a regra e exemplos concretos. Cartões coloridos: regra (azul), exemplo (verde), dúvida (vermelho). Dúvida vermelha bloqueia o cenário.
2. **Formulação.** Cada exemplo verde vira um CEN com Dado · Quando · Então. O valor vem da regra, e o oráculo é o resultado com valor exato.
3. **Revisão.** O PO confirma o cenário como a descrição do comportamento esperado, antes de qualquer código existir (G3).
4. **Automação.** A test-implementation transforma cada CEN em teste de aceitação vermelho, que falha pelo motivo certo.
5. **Desenvolvimento guiado por TDD.** Cada teste de aceitação vermelho se desdobra em testes unitários e de integração, implementados um por vez.
6. **Verde e refatoração.** O CEN fica verde quando todos os seus testes passam. A refatoração ocorre com testes verdes.

## TDD na prática: como a lista de testes sai do cenário
Kent Beck descreve a lista de testes como o primeiro artefato do TDD. A partir de cada CEN, a test-implementation (ou o dev em par) escreve a lista:
- um teste por regra da tabela de decisão;
- um teste por limite da técnica valor-limite (abaixo, no limite, acima);
- um teste por erro declarado no contrato, com o código;
- um teste por transição da máquina de estados, válida e inválida;
- um teste por cenário de falha e de duplicidade.

A lista é lida pelo dev antes da implementação. Cada item é um passo do ciclo vermelho → verde → refatorar. Teste que nasce verde não está provando nada novo: é sinal de que o comportamento já existia ou de que o teste está mal escrito.

## BDD: escrever bem o cenário
- **Linguagem de negócio.** "O cliente cancela o pedido", não "o endpoint POST /cancel retorna 200".
- **Um comportamento por cenário.** Dois "Quando" no mesmo cenário mostram que são dois cenários.
- **Valores concretos.** "Saldo 5 passa a 7", não "saldo aumenta".
- **Sem implementação.** Nada de nomes de tabela, classe, fila ou endpoint no cenário. A técnica pode mudar sem reescrever o cenário.
- **Declarativo.** "O pedido é cancelado" em vez de "o usuário clica no botão cancelar, depois confirma, depois aguarda".

## Armadilhas
- Usar BDD para escrever os testes unitários da regra: o custo é alto e a regra fica escondida atrás da prosa.
- Tratar o cenário como documento para ser aprovado e esquecido: ele precisa virar teste automatizado vermelho.
- Escrever os testes de aceitação depois do código: vira teste de confirmação, não de especificação.
- Ter ATDD sem o PO: o cenário passa a ser opinião do QA.

## Definição de pronto para um cenário (Definition of Ready e of Done)
- **Pronto para automação (DoR):** origem válida; técnica e nível declarados; dado, quando e então com valores; massa sintética definida; sem dúvida vermelha aberta.
- **Pronto (DoD):** teste automatizado existente e vermelho antes do código; verde depois; rastreado na matriz; executado no nível indicado.

## Referências
- Dan North: introduziu o BDD e a linguagem "deve" para comportamento.
- Gojko Adzic: Specification by Example.
- Matt Wynne e Gojko Adzic: Example Mapping.
- Kent Beck: TDD, a lista de testes e o ciclo vermelho-verde-refatorar.
- Bill Wake: os "três amigos" (INVEST e a conversa entre papéis).
- Lisa Crispin e Janet Gregory: testes ágeis e quadrantes de testes.
