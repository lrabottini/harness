# Refatoração com segurança e método Mikado

Refatorar é mudar a estrutura sem mudar o comportamento. A prova é: os testes continuam verdes sem alteração. Se precisou mudar o teste para passar, não era refatoração.

## Catálogo de transformações pequenas (Fowler)
| Transformação | Quando usar | Risco |
|---|---|---|
| Extrair função | Trecho com nome claro e reutilizável | Baixo |
| Renomear | Nome não diz a regra | Baixo (cuidado com API pública) |
| Mover função ou campo | Responsabilidade no módulo errado | Médio: revise dependências |
| Introduzir parâmetro | Função depende de estado global ou de configuração | Baixo |
| Substituir condicional por polimorfismo | Mesmo `switch` em vários lugares | Médio |
| Introduzir objeto de valor | Primitivo carregando regra (dinheiro, CPF) | Médio: migração gradual |
| Remover código morto | Não tem chamador, confirmado por busca e teste | Baixo |

Cada transformação é um commit. Teste verde antes e depois.

## Refatoração sem teste: primeiro o teste
Se a área não tem teste, escreva um teste de caracterização (ver `test-implementation`), congele o comportamento atual, e só então refatore.

## Método Mikado (Ellnestam e Brolund)
Para mudanças grandes que quebram muita coisa ao mesmo tempo:
1. Defina o objetivo (ex.: trocar a forma de cálculo de frete).
2. Tente o objetivo direto. Se quebrar, **anote** o que quebrou como pré-requisito, e desfaça.
3. Para cada pré-requisito, repita: tente, anote, desfaça.
4. Quando um pré-requisito não tem dependências que quebram, faça-o de verdade, num commit.
5. Suba o grafo até o objetivo. Cada nó folha vira um commit pequeno.

O grafo Mikado é o plano. Ele fica no rascunho do PR e atualizado conforme avança.

## Quando não refatorar
- Código que vai ser apagado pela fatia atual.
- Área sem dono, onde a mudança não tem revisor.
- Refatoração "bonita" que não serve a nenhuma fatia. Registre como dívida, com ticket.

## Prova de equivalência
Além dos testes, em casos críticos: compare saídas de execuções antigas e novas com as mesmas entradas (teste de regressão por golden file), ou aplique a propriedade da regra (ver `test-scenarios`).
