# Severidade e classificação

Severidade define a urgência, quem é acionado, o prazo do postmortem e a comunicação. Classe diz de que tipo é o incidente e quem mais entra na sala. Os níveis abaixo são um ponto de partida: ajuste ao negócio em `schema/incident-rules.json`.

| Nível | Critério típico | Resposta |
|---|---|---|
| SEV1 | Indisponibilidade ou perda de dado que afeta a maioria dos usuários ou o negócio; vazamento confirmado de dado pessoal; risco financeiro ou legal imediato | Comando imediato, todos os envolvidos, comunicação a cada 30 a 60 minutos, postmortem em até 5 dias |
| SEV2 | Degradação grave de uma função crítica ou de uma parcela relevante de usuários; exposição de dado pessoal de alcance limitado | Comandante designado, comunicação regular, postmortem em até 10 dias |
| SEV3 | Degradação parcial com contorno, ou problema em ambiente não produtivo com risco potencial | Responsável do serviço, registro e correção no fluxo normal; postmortem opcional |
| SEV4 | Incômodo sem efeito no usuário | Backlog |

## Regras de classificação
1. **Na dúvida, escolha a severidade maior.** Rebaixar depois é barato; subestimar atrasa a resposta e a comunicação.
2. **A severidade é do impacto, não da causa.** Uma linha de configuração pode causar um SEV1.
3. **Reavalie a cada nova informação.** O registro guarda a severidade atual e, na linha do tempo, quando ela mudou.
4. **Dado pessoal sobe o patamar de atenção.** Qualquer incidente com dado pessoal aciona o DPO no mesmo dia, independentemente da severidade técnica.

## Classes
| Classe | Aciona também |
|---|---|
| disponibilidade | Dono do serviço, SRE |
| desempenho | Dono do serviço, arquitetura |
| integridade_dados | Dono do serviço, DPO se houver dado pessoal |
| seguranca | Segurança (`security-testing` para a vulnerabilidade) |
| privacidade | DPO e jurídico (decisão do art. 48) |

Um incidente pode ter mais de uma natureza; escolha a classe dominante e registre as outras no impacto.
