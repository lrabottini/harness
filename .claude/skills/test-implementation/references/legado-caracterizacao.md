# Testes de caracterização (código legado)

Quando o código não tem testes e precisa ser alterado, primeiro se congela o comportamento atual. Teste de caracterização descreve o que o sistema **faz**, não o que deveria fazer.

## Procedimento
1. Escolha a área a alterar e os pontos de entrada.
2. Escreva um teste que chama a entrada com uma entrada representativa e registra a saída real.
3. Confirme o registro com o time: se o comportamento está errado, anote como defeito conhecido, não corrija no teste.
4. Repita com entradas de borda (vazio, limite, inválido) para cobrir o que o código faz de fato.
5. Só então refatore. Os testes de caracterização devem continuar verdes.
6. Defeito encontrado vira CR ou ticket. Corrigir o defeito muda o teste de caracterização, com aprovação.

## Rótulo
Teste de caracterização carrega o rótulo `caracterizacao` e o identificador do ticket de legado. O tests_check.py trata como teste de regressão (referência a BUG-xxx ou ticket).

## Limite
Teste de caracterização não substitui cenário de aceitação. Ele protege o comportamento atual enquanto a mudança acontece; a mudança nova tem CEN próprio.
