# Comentários convencionais (Conventional Comments)

Rótulo antes do comentário diz o peso do achado. Sem rótulo, o autor não sabe se pode seguir sem mudar.

| Rótulo | Peso | Bloqueia? | Exemplo |
|---|---|---|---|
| bloqueador | Defeito ou risco que não pode ir para produção | Sim | "bloqueador: a consulta concatena o id do pedido; use parâmetro" |
| alto | Problema sério de corretude, segurança, dado ou contrato | Sim | "alto: o estorno não é idempotente; repetir a chamada duplica o crédito" |
| médio | Problema real que pode ser resolvido em seguida, com plano | Não (exige resposta ou correção) | "médio: o timeout de 30 s não tem retentativa" |
| sugestão | Melhoria que o autor pode ou não aceitar | Não | "sugestão: extrair a validação para uma função própria" |
| nit | Detalhe de estilo ou nome, de baixo custo | Não | "nit: 'lst' seria mais claro como 'pedidos'" |
| pergunta | Dúvida genuína de quem revisa | Não, até a resposta | "pergunta: o cancelamento vale para pedido com entrega parcial?" |
| elogio | Reconhecimento específico | Não | "elogio: a constante nomeada deixa a regra rastreável à spec" |

## Como escrever bem
- Comece pelo rótulo, depois o problema, depois a razão e a proposta.
- Uma ideia por comentário. Comentário longo com cinco ideias perde três.
- Proposta concreta quando bloqueia: "use PRAZO_BOLETO_HORAS", e não "melhore isso".
- Link para a fonte quando existir: spec, ADR, CEN, documentação da linguagem.

## No relatório
Achado em `templates/REVISAO.md` com rótulo, arquivo:linha, problema, correção e identificador REV-NNN para bloqueador e alto.
