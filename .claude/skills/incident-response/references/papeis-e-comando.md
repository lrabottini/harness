# Papéis e comando

Em incidente grave o maior risco é a bagunça: todos depurando, ninguém comunicando, duas pessoas desfazendo o trabalho uma da outra. A prática de comando de incidente, derivada de sistemas de resposta a emergências e adotada por equipes de SRE, resolve isso separando funções.

## Funções
| Função | O que faz | O que não faz |
|---|---|---|
| Comandante | Decide, coordena, mantém o quadro geral e passa o comando quando cansar | Não depura: quem depura perde a visão do conjunto |
| Operação (técnica) | Investiga e executa a mitigação | Não decide sozinha mudar a severidade nem comunicar fora |
| Comunicação | Atualiza interno e externo na cadência combinada, numa única fonte de verdade | Não especula sobre a causa |
| Escriba | Mantém a linha do tempo em tempo real | Não opina |
| Ligação com o DPO | Informa o DPO e leva a decisão sobre comunicação à ANPD e aos titulares | Não decide a comunicação |

Em incidente pequeno uma pessoa acumula funções; o importante é que as funções existam e estejam nomeadas.

## Regras
1. **Um comandante por vez.** Troca de comando é explícita e registrada na linha do tempo.
2. **Funções, não nomes.** O registro usa o papel (tech lead de plantão, SRE), e nunca nome de pessoa: preserva a cultura sem culpa e evita dado pessoal no arquivo.
3. **O agente não opera produção.** O guard do harness bloqueia ações em produção. O agente apoia na análise de logs fornecidos, no registro, na linha do tempo, no rascunho do postmortem e no acompanhamento das ações; quem executa na produção é a operação humana.
4. **Plantão tem descanso.** Incidente longo troca de pessoas; cansaço produz o segundo incidente.
