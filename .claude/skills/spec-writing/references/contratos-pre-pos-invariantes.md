# Contratos de operação: pré-condições, pós-condições e invariantes

Bertrand Meyer (*Object-Oriented Software Construction*, Design by Contract) define o contrato de uma operação em três partes:

- **Pré-condição:** o que deve ser verdade para a operação ser chamada. Quem chama é responsável por garantir.
- **Pós-condição:** o que é verdade depois que a operação termina com sucesso. Quem implementa é responsável por garantir.
- **Invariante:** o que é sempre verdade sobre o estado do sistema, antes e depois de cada operação.

## Aplicação na especificação
Cada OP-xxx lista:
- **Pré-condições:** autenticação, estado do pedido, papel do chamador.
- **Efeitos (pós-condições):** estado final, saldo, registros criados.
- **Erros:** cada erro com a condição em que ocorre (quando a pré-condição não se cumpre, o erro diz qual).
- **Invariantes:** por exemplo, saldo do estoque nunca negativo; pedido CANCELADO nunca volta a PAGO.

## Por que importa
Pré-condição explícita separa "o cliente errou" (erro de contrato) de "o sistema falhou" (defeito). Pós-condição explícita vira teste de efeito. Invariante explícito vira teste de propriedade (ver `test-scenarios`).
