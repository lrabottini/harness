# Linguagem normativa (RFC 2119 e RFC 8174)

A RFC 2119 (Bradner) define palavras-chave com significado técnico fixo, e a RFC 8174 esclarece que valem só em maiúsculas:

| Palavra | Significado | Exemplo |
|---|---|---|
| DEVE (MUST) | Obrigatório, sem exceção | O sistema DEVE recusar o cancelamento de pedido enviado |
| NÃO DEVE (MUST NOT) | Proibido | O sistema NÃO DEVE registrar o CPF em log |
| DEVERIA (SHOULD) | Recomendado; exceção exige justificativa | O sistema DEVERIA responder em até 800 ms |
| NÃO DEVERIA (SHOULD NOT) | Desaconselhado; exceção exige justificativa | O sistema NÃO DEVERIA aceitar payload acima de 1 MB |
| PODE (MAY) | Opcional | O sistema PODE enviar cópia da notificação ao operador |

## Regras
- Use as palavras só em maiúsculas quando têm sentido normativo. "deve" em minúsculas é conversa, e o `spec_check.py` aponta.
- Cada DEVE tem teste. Cada DEVERIA tem justificativa para o desvio. Cada PODE tem comportamento definido nos dois casos.
- Não misture "deve" com "precisa", "tem que" e "é necessário" no mesmo documento: escolha uma forma.

Referências: S. Bradner, RFC 2119 (1997); B. Leiba, RFC 8174 (2017).
