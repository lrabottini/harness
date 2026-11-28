# Runbooks e playbooks (SRE)

O livro *Site Reliability Engineering* (Beyer, Jones, Petoff, Murphy) trata do runbook como ferramenta de operação sob pressão: o on-call abre o runbook às três da manhã sem contexto. Por isso cada passo é específico, executável e curto.

## Propriedades de um bom runbook
- **Acionável:** cada passo é uma ação, com comando ou tela.
- **Seguro:** o primeiro passo nunca piora a situação. Desligar flag antes de reverter deploy quando possível.
- **Verificável:** cada passo diz como confirmar que funcionou.
- **Curto:** o primeiro passo cabe numa tela.
- **Atualizado:** data de última revisão e dono.

## Playbook versus runbook
Runbook é o procedimento de uma tarefa. Playbook é a sequência de decisões para um tipo de incidente. O harness usa runbook por serviço, com seções fixas (deploy, rollback, flags, métricas, alertas, diagnóstico, dependências, contatos).

## Teste
Runbook é validado ensaiando o rollback em paridade. Quem não escreveu o código deve conseguir executar o passo.
