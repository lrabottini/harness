# Independência, ética e papel de staff na revisão

## Independência
Quem revisa não escreveu o código. Quem escreveu não aprova. Em time pequeno, a independência vem de um revisor de outro subsistema ou de contexto limpo: a revisão é feita por alguém que não acompanhou a construção, para ler o que está escrito e não o que o autor pretendia.

Subagentes de revisão (como o `code-reviewer` do harness) cumprem esse papel com contexto limpo, e não substituem a revisão humana de quem é dono do módulo.

## Papel de staff
Staff revisa para além do diff:
- **Design e impacto:** a mudança cria dívida em outro time? Ela é reversível? Ela combina com a direção da arquitetura?
- **Mentoria:** cada achado explicado é uma aula; cada pergunta bem feita ensina o autor a ver o problema.
- **Padrão:** quando o mesmo problema aparece em três revisões, vira regra, checklist ou ferramenta (retroalimentação).
- **Decisão:** quando autor e revisor divergem, o staff decide ou escala, e registra a decisão.

## Ética
- Não aprove o que você não entendeu. "Não entendi, explique" é um veredito válido.
- Não bloqueie por ego ou por preferência pessoal.
- Não use a revisão para cobrar pessoas. A revisão cobra o código.
- Não reescreva o PR de outro sem combinar: sugira, e deixe o autor decidir.
- Respeite o prazo combinado e avise quando não puder revisar.
- Trate informação sensível que aparece na revisão (segredo, dado pessoal) como incidente: não copie para o comentário, avise a segurança.
