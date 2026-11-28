# Cenários de segurança e de LGPD

Esta skill planeja os cenários; a análise de ameaça é do security-testing e a classificação de dado é do lgpd-privacy-review. Os cenários nascem da matriz de autorização da spec e da classe de cada campo.

## Autorização (OWASP ASVS, controle de acesso)
Para cada papel da matriz e cada ação:
- Ação permitida: teste positivo com valor de resultado.
- Ação negada: teste negativo que confere o código e confirma que nada mudou.
- Recurso de outro usuário: a resposta não revela a existência do recurso (mesmo código de "não encontrado").
- Escalada de papel: tentar a ação de um papel superior com o token do papel inferior.
- Parâmetro manipulado: trocar o identificador do recurso por outro válido de outro usuário (IDOR).
- Token expirado ou revogado: recusa imediata.

## Entrada e saída (OWASP WSTG)
- Injeção em campo de texto (SQL, comandos, template), com carga sintética.
- Saída com caractere especial: escape correto, sem execução.
- Tamanho excessivo: recusa com código definido, sem derrubar o serviço.
- Mass assignment: campo não permitido no corpo da requisição é ignorado ou recusado.

## LGPD (classe de dado da spec)
Para cada campo de classe pessoal ou sensível:
- **Mascaramento:** o valor não aparece em log, erro, métrica ou resposta indevida.
- **Retenção:** a rotina elimina ou anonimiza o campo após o prazo declarado, e o status do registro permanece coerente.
- **Acesso restrito:** só o papel autorizado lê o campo; a leitura é auditada.
- **Exportação:** a exportação para o titular inclui o dado e não inclui o de terceiros.
- **Exclusão e direitos do titular:** a eliminação ou anonimização remove o dado em todas as cópias (réplica, cache, log).
- **Dado sintético em teste:** a massa de teste não contém dado real; o scanner da harness confere.

## O que o cenário não substitui
Teste de penetração e análise de ameaça são do security-testing. Parecer de base legal e de retenção é do DPO. Esta skill garante que cada controle decidido tem cenário que o verifica.
