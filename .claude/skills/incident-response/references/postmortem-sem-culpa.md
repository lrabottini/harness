# Postmortem sem culpa

O postmortem existe para o sistema aprender. A cultura sem culpa, difundida por equipes de SRE e de engenharia de confiabilidade, parte de uma observação prática: pessoas que temem ser punidas escondem falhas, e o que fica escondido volta a acontecer.

## Estrutura
| Seção | Pergunta que responde |
|---|---|
| Resumo | O que aconteceu, em poucas frases |
| Impacto | Quem foi afetado, por quanto tempo, com que gravidade |
| Causa raiz e fatores contribuintes | Que condições do sistema permitiram a falha e atrasaram a detecção |
| O que funcionou | O que ajudou e deve ser mantido |
| O que não funcionou | Onde o sistema, o processo ou a ferramenta falhou |
| Ações | O que muda, com dono, prazo e tipo |

A linha do tempo fica na seção própria do registro e é a base da análise.

## Como escrever sem culpa
- Descreva o **sistema e as decisões no contexto em que foram tomadas**, não as pessoas. "A configuração permitia o valor inválido" e não "fulano configurou errado".
- **Erro humano não é causa raiz.** É o começo da pergunta: o que tornou esse erro fácil de cometer e difícil de detectar? Falta de validação, de revisão, de teste, de alerta?
- **Há quase sempre mais de uma causa.** Evite a causa única; liste os fatores contribuintes.
- **Cuidado com os "cinco porquês".** São úteis para aprofundar, mas conduzem a uma cadeia única; combine com o diagrama de fatores.
- **Registre o que funcionou.** Reconhecer o que deu certo mantém o que é bom.

O `incident_check.py` aponta linguagem de culpa e erro humano como causa raiz como pendência. A detecção é heurística: ela não substitui a leitura de quem revisa.

## Prazo e revisão
Rascunho em até 5 dias para SEV1 e 10 para SEV2, contados da resolução, e revisão em reunião curta com quem participou. O postmortem é publicado para o time e fica versionado junto do registro.
