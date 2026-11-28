# LINDDUN: ameaças de privacidade por fluxo

LINDDUN (Wuyts, Sion e Joosen, KU Leuven) é o complemento de privacidade do STRIDE. Analisa cada fluxo que trata dado pessoal e pergunta o que pode dar errado para o titular.

| Categoria | Pergunta | Exemplo de controle |
|---|---|---|
| Linkability | Dá para ligar registros do mesmo titular? | Identificador pseudonimizado por contexto |
| Identifiability | Dá para identificar o titular a partir dos dados? | Remover quase-identificadores; agregação |
| Non-repudiation | O titular não consegue negar uma ação que não quer que seja provada? | Registro proporcional, sem dado além do necessário |
| Detectability | Dá para saber que o titular tem dado no sistema? | Respostas neutras a consultas de existência |
| Disclosure of information | O conteúdo do dado vaza? | Criptografia, controle de acesso, mascaramento em log |
| Unawareness | O titular não sabe o que acontece com o dado? | Política clara; aviso de tratamento |
| Non-compliance | A operação viola lei ou política? | Base, retenção, contrato, transferência |

## Uso no 06-lgpd
Cada linha: ID (AMEA-P-NNN), fluxo (F-NN), categoria, controle, teste (PRV-xxx). O checador exige controle e teste em cada linha.

## Relação com a segurança
Quando a ameaça é de acesso indevido (elevação de privilégio, divulgação por vulnerabilidade), o caso de abuso é do security-testing; o LINDDUN registra a consequência para o titular e a base legal.
