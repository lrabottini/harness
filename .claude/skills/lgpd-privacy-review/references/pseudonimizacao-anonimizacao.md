# Pseudonimização e anonimização

## Diferença que muda tudo
- **Pseudonimização:** o dado não identifica sem informação adicional guardada separadamente. Continua dado pessoal (art. 13, §4º).
- **Anonimização:** o dado não pode ser associado ao titular por meios técnicos razoáveis, de forma irreversível. Não é dado pessoal, mas a prova de irreversibilidade é do controlador.

## Técnicas
| Técnica | Tipo | Reversível? | Armadilha |
|---|---|---|---|
| Tokenização (token com cofre separado) | Pseudonimização | Sim, com o cofre | Cofre no mesmo banco que o token |
| Hash com chave (HMAC) | Pseudonimização | Sim, por quem tem a chave | Hash sem chave é fácil de reverter em campos pequenos |
| Mascaramento (***.***.***-12) | Pseudonimização | Parcialmente | Mascarar pouco revela o resto |
| Agregação | Anonimização possível | Não, se o grupo for grande | Grupos pequenos reidentificam |
| k-anonimato (Sweeney) | Anonimização | Não | Não protege contra conhecimento externo |
| Privacidade diferencial (Dwork) | Anonimização estatística | Não | Exige orçamento de privacidade e calibragem |
| Supressão de quase-identificadores | Anonimização | Não | CEP, data e cargo juntos identificam |

## Teste de reidentificação
Declarar anonimização exige teste: tentar associar o registro anonimizado ao titular com as informações que um terceiro teria. Se conseguir, não é anonimização.

## Regra do harness
Campo declarado "anonimização" com reversível "sim" é bloqueante: é pseudonimização e continua sendo dado pessoal. Anonimização sem teste de reidentificação é bloqueante.
