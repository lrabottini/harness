# Técnicas de elicitação

Requisito não surge pronto de uma fonte. Cada fonte revela uma parte, e cada técnica revela um tipo diferente de informação. A escolha depende de quem sabe o quê e de quanto a pessoa consegue dizer sem ver algo concreto.

| Técnica | Quando usar | O que revela | Cuidado |
|---|---|---|---|
| Entrevista estruturada | Stakeholder com conhecimento de regra | Regras, exceções, motivos | Perguntar o porquê, não só o quê |
| Observação de trabalho | Processo manual que o sistema vai substituir | Passos que ninguém escreveu | A pessoa muda o comportamento quando é observada |
| Workshop com protótipo | Interface ou fluxo novo | Expectativas divergentes cedo | Protótipo de papel ou clicável, nunca código final |
| Análise de documentos e código | Sistema existente | O comportamento real atual | Código mostra o que faz, não o que deveria |
| Mapeamento de histórias (story mapping, Patton) | Escopo amplo | Ordem, fatias de valor, o que fica de fora | Mapa grande demais vira lista |
| Event Storming (Brandolini) | Domínio complexo com eventos | Eventos, comandos e políticas do negócio | Exige participação de quem decide |
| Análise de tarefas e jobs-to-be-done (Christensen) | Dúvida sobre o que o cliente contrata | A tarefa real que a solução resolve | Não confundir a tarefa com a funcionalidade pedida |
| Exemplo por exemplo (Adzic, Gottesdiener) | Regra ambígua | Casos concretos que validam a regra | Exemplos sem os casos de erro dão falsa segurança |

## Ordem recomendada
1. Contexto e problema (por que agora, para quem).
2. Fluxo atual (como é feito hoje, com exceções).
3. Regras e exceções, com exemplo concreto para cada uma.
4. Qualidades (desempenho, segurança, privacidade) com número.
5. Fora de escopo, explícito.

## Sinal de elicitação fraca
Requisito que só repete a solução pedida ("quero um botão de cancelar") sem dizer o problema. Volte ao porquê antes de redigir.

Referências: Ellen Gottesdiener (*Requirements by Collaboration*), Jeff Patton (*User Story Mapping*), Alberto Brandolini (*Introducing EventStorming*), Clayton Christensen (*Competing Against Luck*), Gojko Adzic (*Specification by Example*).
