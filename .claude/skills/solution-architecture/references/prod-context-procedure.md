# Procedimento seguro para contexto de produção

O `scan_stack.py` lê o repositório. Ele não lê configuração de produção, e não deve. Quando a arquitetura precisa de dado que só existe em produção (versão exata do banco, volume real, topologia de réplicas, limites de conexão), o time responde pelo formulário abaixo, sem colar valores de configuração no chat nem no repositório.

## Regras
1. **Nenhum segredo.** Senha, token, string de conexão completa e chave nunca entram no formulário. Descreva o tipo de credencial, não o valor.
2. **Valores agregados, não registros.** Volume de linhas e de requisições em faixas ou percentis, nunca dados de pessoas.
3. **Canal seguro.** O formulário preenchido vai ao repositório da feature em `docs/specs/<feature>/evidence/prod-context.md` apenas com os campos não sensíveis. Qualquer outro material vai por canal aprovado pela segurança, nunca por chat.
4. **Revisão.** O security-testing confere o formulário antes de a arquitetura usá-lo.
5. **Rastreio.** Cada informação de produção cita a fonte (painel, consulta, documento) e a data.

## O que o agente pede
Use `templates/prod-context-form.md`. O agente lista as perguntas que faltam a partir das lacunas do `03-stack-context.md` e não tenta obter a informação por outro meio.
