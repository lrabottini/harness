# Casos de uso e histórias de usuário

Dois formatos complementares para expressar comportamento do ponto de vista de quem usa o sistema. Não competem: o caso de uso detalha uma interação; a história de usuário planeja o trabalho em fatias.

## Casos de uso (Alistair Cockburn, *Writing Effective Use Cases*)
Descrevem um objetivo de um ator contra o sistema, com:
- **Ator principal e objetivo** em uma frase.
- **Pré-condições e garantias de sucesso** (o que é verdade no início e no fim).
- **Fluxo principal** numerado, em passos de uma frase, com o que o ator faz e o que o sistema responde.
- **Extensões**: condições de falha ou desvio, com o passo onde ocorrem e como o fluxo volta ou termina.
- **Nível**: resumo (dias), usuário (uma sessão) ou subfunção (um passo de um processo maior).

Cockburn recomenda começar pelo nível de usuário e descer só quando o detalhe é necessário.

## Histórias de usuário (Mike Cohn, *User Stories Applied*)
Formato "Como <papel>, quero <ação>, para <valor>". A história é um convite à conversa, não a especificação. Seus critérios de aceite são a especificação mínima.

Critério INVEST (Bill Wake): Independente, Negociável, Valiosa, Estimável, Small (pequena), Testável.

## Quando usar cada um
| Situação | Formato |
|---|---|
| Interação complexa com exceções e atores múltiplos | Caso de uso |
| Planejamento de fatias e priorização | História |
| Integração entre sistemas sem usuário humano | Caso de uso com ator sistema |

## Armadilhas
- História sem valor explícito vira tarefa técnica disfarçada.
- Caso de uso sem extensões mostra só o caminho feliz, e o teste fica incompleto.
- Caso de uso extenso demais: divida por nível de objetivo.

## No harness
Cada história ou caso de uso gera requisitos com origem e critério de aceite em Dado/Quando/Então. O `gap_check.py` cobra o critério; o formato é escolha da equipe, desde que o resultado seja verificável.
