# Direitos do titular como capacidade do sistema

O art. 18 garante nove direitos. Um direito que o sistema não consegue atender é violação, mesmo que a política de privacidade o prometa. Por isso cada direito é uma **capacidade**: existe um endpoint, um processo operacional ou uma função, e há um teste.

## Matriz de direitos (modelo na seção 6 do 06-lgpd)
| Direito | Capacidade mínima | Teste |
|---|---|---|
| Confirmação de tratamento | Resposta sim ou não por titular | PRV-DIR-01 |
| Acesso | Exportação dos dados do titular | PRV-DIR-02 |
| Correção | Alteração com registro | PRV-DIR-03 |
| Anonimização, bloqueio ou eliminação | Processo que elimina ou anonimiza o desnecessário | PRV-DIR-04 |
| Portabilidade | Exportação em formato estruturado (JSON ou CSV) | PRV-DIR-05 |
| Eliminação por consentimento | Remoção dos dados tratados com base em consentimento | PRV-DIR-06 |
| Informação sobre compartilhamento | Lista de terceiros e operadores | PRV-DIR-07 |
| Informação sobre não consentir | Texto acessível e fluxo de recusa | PRV-DIR-08 |
| Revogação do consentimento | Retirada que para o tratamento baseado em consentimento | PRV-DIR-09 |

## Quando um direito "não se aplica"
Eliminação e revogação por consentimento não se aplicam quando a base não é consentimento. Nesse caso o direito continua na matriz, com a justificativa e um teste que confirma a resposta de "não aplicável". Negar um direito por conta própria é proibido: a justificativa é jurídica.

## Prazo de atendimento
O prazo é definido pelo DPO e pela regulamentação vigente. O sistema registra quando o pedido chegou, quando foi atendido e por qual processo, para provar o atendimento.

## Verificação ponta a ponta
Além do teste unitário, o teste de direito percorre o fluxo inteiro: o pedido entra, o dado é localizado em todas as cópias (inventário por fluxo), a ação é aplicada e a prova é registrada.
