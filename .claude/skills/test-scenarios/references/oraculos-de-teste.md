# Oráculos de teste

Oráculo é o mecanismo que decide se o resultado de um teste está certo. Sem oráculo, o teste executa e não prova nada. James Bach e Cem Kaner descrevem oráculos como fonte de expectativa: o que deveria acontecer, segundo quem.

## Fontes de oráculo (heurística HICCUPPS, Bach)
- **História**: o comportamento anterior é o esperado.
- **Imagem**: a interface e a marca são coerentes com o padrão.
- **Comparável**: outro produto ou versão faz igual.
- **Claims**: o que a especificação, o contrato ou a documentação afirmam.
- **Consistência**: é coerente com o restante do sistema.
- **Uso**: um usuário razoável espera isso.
- **Propósito**: o resultado serve ao objetivo do negócio.
- **Estatuto**: obedece a lei, a norma e a política.

## Oráculo na prática
- **Valor esperado concreto** (oráculo de especificação): o saldo passa de 5 para 7. É o mais forte e o que o harness exige.
- **Propriedade** (oráculo de invariante): o total dos itens não muda após a devolução ao estoque.
- **Referência independente** (oráculo de implementação alternativa): um cálculo lento e simples confere o rápido.
- **Comparação com versão anterior** (oráculo de regressão): o resultado é igual ao gravado.

## Armadilhas
- Oráculo circular: o teste calcula o esperado com o mesmo código que testa.
- Asserção que só verifica que algo existe, sem valor.
- Oráculo de regressão que grava um bug como esperado.

## No harness
O `scenarios_check.py` exige valor concreto em cada cenário. O `tests_check.py` confere a asserção no teste implementado.
