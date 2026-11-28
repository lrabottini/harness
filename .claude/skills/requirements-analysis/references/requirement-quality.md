# Qualidade de requisitos

## Checklist por requisito (ISO/IEC/IEEE 29148)

| Critério | Pergunta de verificação |
|---|---|
| Necessário | Se removermos, alguém perde algo? Há origem? |
| Não ambíguo | Duas pessoas leriam a mesma coisa? |
| Completo | Ator, gatilho, resultado e condições estão presentes? |
| Singular | Descreve uma única coisa? (um “deve” por requisito) |
| Viável | Cabe em prazo, custo e restrições conhecidas? |
| Verificável | Dá para escrever um teste com resultado objetivo? |
| Consistente | Não contradiz outro requisito ou regra existente? |
| Rastreável | Tem ID, origem e, depois, cenário e teste? |

## Moldes EARS (português)

| Padrão | Molde | Exemplo |
|---|---|---|
| Sempre | O sistema deve `<resposta>` | O sistema deve registrar cada tentativa de cancelamento em log de auditoria. |
| Evento | Quando `<gatilho>`, o sistema deve `<resposta>` | Quando o cliente confirmar o cancelamento, o sistema deve devolver os itens ao estoque. |
| Estado | Enquanto `<estado>`, o sistema deve `<resposta>` | Enquanto o pedido estiver em separação, o sistema deve bloquear a edição do endereço. |
| Comportamento indesejado | Se `<condição>`, então o sistema deve `<resposta>` | Se o pedido já foi enviado, então o sistema deve recusar o cancelamento com a mensagem X. |
| Opcional | Onde `<recurso>`, o sistema deve `<resposta>` | Onde o cliente optar por SMS, o sistema deve enviar o aviso por SMS. |
| Complexo | Combinação dos anteriores | Enquanto o pedido estiver pago, quando o cliente cancelar, o sistema deve iniciar o estorno. |

## Critério de aceite

Dado (contexto com valores) · Quando (ação) · Então (resultado observável). Sempre com valores reais: “pedido P-100 pago por boleto, enviado há 10 h”, não “pedido enviado”.

## Vocabulário que exige pergunta

Termos sem medida: rápido, lento, simples, fácil, amigável, intuitivo, adequado, apropriado, suficiente, robusto, escalável, seguro, flexível, eficiente, otimizado, moderno, melhor, tempo real, imediatamente.
Termos que escondem casos: etc., entre outros, e/ou, quando necessário, se aplicável, conforme necessário, normalmente, geralmente.
Universais a verificar: sempre, nunca, todos.

O `gap_check.py` marca esses termos automaticamente.

## Solução disfarçada de requisito

Sinais: nome de tecnologia (Kafka, Redis, tabela, endpoint, microsserviço), elemento de tela (botão, modal), mecanismo (cron, fila).
Tratamento: pergunte se é **necessidade** ou **imposição**. Necessidade: reescreva pelo resultado esperado (“o cliente deve ser avisado em até 1 minuto”). Imposição: registre como restrição (RC) com o decisor e a origem.

## Requisito composto

Mais de um “deve”, ponto e vírgula, “além disso”, “também”. Divida em requisitos singulares, cada um com origem e critério de aceite próprio.

## Priorização

MoSCoW com justificativa. Quando houver disputa, use impacto no objetivo de negócio (Kano: básico, desempenho, encantador) e custo de atraso. Prioridade sem motivo é opinião.
