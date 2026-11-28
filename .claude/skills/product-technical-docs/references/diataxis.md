# Diátaxis: quatro tipos de documentação

Daniele Procida organizou a documentação em quatro quadrantes, cada um com uma função diferente. Misturar funções num mesmo texto é a causa mais comum de documentação ilegível.

| Tipo | Pergunta do leitor | Função | Exemplo no harness |
|---|---|---|---|
| Tutorial | "Me ensine a fazer" | Aprendizado guiado | Primeiro cancelamento de pedido em ambiente de teste |
| Como fazer (how-to) | "Como resolvo X?" | Tarefa específica | Como desligar a flag `novo_cancelamento` |
| Referência | "O que é X exatamente?" | Descrição precisa | Contrato OpenAPI, variáveis de ambiente, códigos de erro |
| Explicação | "Por que é assim?" | Entendimento | Por que o boleto tem janela de 24 horas |

## Aplicação
- O **resumo de produto** é explicação e how-to.
- O **runbook** é how-to puro: passos de operação.
- O **contrato** e o **README de variáveis** são referência.
- O **ADR** é explicação de decisão.

Cada texto declara o tipo no título ou na primeira linha. Se o texto mistura dois tipos, separe.
