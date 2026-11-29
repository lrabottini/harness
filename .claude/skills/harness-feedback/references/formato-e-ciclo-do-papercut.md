# Formato e ciclo do papercut

Papercut é um corte pequeno: um atrito que sozinho não derruba nada, mas custa tempo de todos que passam por ele. A ideia vem de relatos de operação de agentes em larga escala, em que o próprio agente percebe que está lutando contra uma ferramenta e registra o problema para o dono corrigir, em vez de apenas contorná-lo em silêncio.

## Campos (formato fixo)
| Campo | Conteúdo |
|---|---|
| skill | Nome da skill afetada, ou `harness`, `hook`, `plugin` |
| componente | skill, verificador, hook, referencia, template ou processo |
| severidade | baixa (incômodo), media (perda de tempo), alta (trava o trabalho) |
| o_que_tentei | O comando ou passo, com o contexto mínimo |
| o_que_esperava | O resultado que a documentação ou o exemplo prometem |
| o_que_aconteceu | O resultado real, com a mensagem de erro sem dados sensíveis |
| correcao_sugerida | O que mudaria para resolver, concreto |
| evidencia | arquivo:linha, ou verificador com código de saída |

O formato é fixo porque o agrupamento depende dele: dois papercuts só são "o mesmo" se tiverem a mesma skill e o mesmo componente.

## Estados
nova → triada → promovida (virou FAL) → resolvida. Saídas laterais: duplicada (aponta o original) e descartada (com motivo).

## Por que o próprio agente registra
O agente sabe quando está gastando tentativas contra um erro estranho. Registrar tem dois efeitos: o dono recebe um relato reproduzível, e a sessão atual para de insistir num contorno caro. O custo de registrar é uma chamada de comando; o custo de não registrar é o mesmo atrito para o próximo.

## Concorrência
Duas sessões podem registrar ao mesmo tempo. O número é reservado criando o arquivo de forma exclusiva; se o nome já existe, tenta o próximo. Um relato de operação descreve justamente o oposto como defeito real: duas sessões escrevendo no mesmo arquivo temporário e alterando o trabalho uma da outra.
