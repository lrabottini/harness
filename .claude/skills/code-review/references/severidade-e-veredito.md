# Severidade e veredito

## Regra de decisão (o checador confere)
- **REPROVADO:** há bloqueador ou alto aberto. Não entra em produção até fechar.
- **APROVADO COM RESSALVAS:** não há bloqueador nem alto aberto, mas há médio aberto. O autor responde ou corrige antes do merge, e o médio tem registro.
- **APROVADO:** só sugestões, nits, perguntas respondidas e elogios.

Veredito que contradiz os achados é bloqueante. Aprovar com alto aberto é transferir o risco para quem não revisou.

## Fechar um achado
Um achado fecha quando: a correção foi feita e está no diff revisado (o revisor confirma), ou o autor provou que o comportamento está correto (com evidência), ou o revisor aceitou por escrito um risco com dono e prazo. O relatório registra "resolvido em AAAA-MM-DD".

## Severidade não é gravidade do autor
Um achado alto pode estar em uma linha de duas letras. A pergunta é o que acontece em produção se o defeito existir: dinheiro, dado pessoal, segurança, disponibilidade, contrato com outro time.

## Escada de consequência
Corretude e dado (alto) > segurança exposta (alto ou bloqueador) > desempenho em caminho quente (médio) > manutenção (médio ou sugestão) > estilo (nit).
