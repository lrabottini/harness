# Mudança emergencial e revisão posterior

Para parar um incidente pode ser necessário mudar o código em produção com pressa. A gestão de mudança do ITIL prevê esse caminho como mudança emergencial: aprovação acelerada, com a revisão feita depois. O `sdlc-flow` o trata como o tipo de fluxo "emergencial".

## O que a pressa pode pular
- A espera por revisão completa antes do merge, desde que haja um revisor que olhe a mudança antes de ela ir para produção.
- A especificação e a arquitetura completas da correção, que são recuperadas depois.

## O que nunca é pulado
- O guard e a varredura de segredos e de dados pessoais.
- Branch própria e PR; nunca commit direto na branch protegida, nem push forçado.
- Um teste que reproduz o defeito, mesmo que escrito logo após a correção.
- Registro da exceção em `decisoes.md` do `sdlc-flow`, com o motivo.

## Revisão posterior
Em até um dia útil depois da resolução, a correção passa pela revisão completa (`code-review`): independência do autor, veredito, sugestões. O registro do incidente guarda `mudanca_emergencial: sim`, a `correcao` (branch, PR ou commit) e a data de `revisao_posterior_em`. Sem a revisão, o incidente não fecha.

## Dívida a pagar
Mudança emergencial gera dívida: teste que faltou, spec que não descreve o novo comportamento, documentação desatualizada. Se o comportamento mudou, abre-se CR na spec. O postmortem lista essas pendências como ações.

## Quando não usar
Se a mitigação por flag ou reversão resolve, a correção segue o fluxo normal e não precisa de caminho emergencial.
