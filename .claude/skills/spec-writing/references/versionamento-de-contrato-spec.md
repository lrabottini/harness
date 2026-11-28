# Versionamento de contrato na especificação

O contrato é promessa a quem consome. A especificação registra a política de versão antes da implementação, para que a arquitetura e o desenvolvimento não decidam isso por conta própria.

## O que a especificação declara
- **Versão atual** da operação ou mensagem, e como o consumidor a identifica (cabeçalho, caminho, campo).
- **Compatibilidade:** quais mudanças são compatíveis (campo opcional novo) e quais quebram (campo removido, tipo mudado, obrigatoriedade nova).
- **Deprecação:** como um campo ou operação é marcado, com prazo mínimo antes da remoção.
- **Consumidores conhecidos:** quem usa o contrato, para avisar antes de quebrar.

## Relação com o harness
A regra de quebra está em `feature-development/references/contratos-e-compatibilidade.md`. A especificação define a política; a implementação a aplica. Mudança de contrato depois do G1 exige CR e reaprovação, como toda mudança de comportamento.
