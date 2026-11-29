# Triagem e promoção para FAL

A triagem é humana e leve: o dono do harness olha os papercuts novos uma vez por semana e decide o destino de cada um. Papercut parado sem triagem é o que mais desestimula quem registra.

## Decisões possíveis
1. **Duplicada:** já existe papercut igual. Marque `duplicada` e aponte o original em `duplicata_de`.
2. **Descartada:** não é defeito do harness (uso errado, erro do projeto). Registre o `motivo`; descarte sem motivo some com o sinal.
3. **Triada:** é real e vai para o dono da skill, com `dono` preenchido e a correção planejada.
4. **Promovida:** vira falha confirmada, com causa raiz e ação.

## Quando promover a FAL
- Três ou mais papercuts abertos na mesma skill e componente: deixou de ser atrito isolado.
- Um papercut de severidade alta, confirmado e reproduzido pelo dono.
- Um papercut que revela uma regra que deveria ter barrado um erro (falsa aprovação).

Promover exige criar a FAL e a ACAO primeiro (`templates/FAL.md`, `templates/ACAO.md`) e só depois mudar o status. O `papercut_check.py` bloqueia promoção para FAL inexistente.

## Resolução
Quando a correção for publicada, `resolvida` com `resolvida_em` (versão do plugin ou commit). A resolução entra no histórico da skill. Se o atrito voltar, abra um novo papercut citando o antigo: reincidência é sinal de que a correção atacou o sintoma.

## Idade
Nova há mais de 7 dias, ou alta há mais de 2, e triada há mais de 14 sem destino, aparecem como pendência no verificador.
