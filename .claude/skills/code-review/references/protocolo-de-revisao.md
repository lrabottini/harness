# Protocolo de revisão

A revisão tem uma ordem. Quem começa pelo estilo gasta a atenção onde ela vale menos e perde o que importa: se a mudança deveria existir, se faz o que a spec pede, se está testada.

## Ordem
1. **Contexto (5 a 10 min):** spec da feature (o que deve acontecer), arquitetura (o que foi decidido e as premissas), cenários (o que deve ser provado), execucao.md (o que foi executado). Sem contexto, a revisão vira opinião sobre código.
2. **Escopo e intenção:** o diff faz só o que o escopo diz? Há mudança escondida? A descrição do PR explica o porquê?
3. **Design e funcionalidade:** a solução está no lugar certo? Faz o que a spec pede? Há caso de borda ou de falha que não foi considerado? Há solução mais simples?
4. **Testes:** os testes provam o comportamento, falhariam se a regra quebrasse, e cobrem os cenários? (ver `revisao-de-testes.md`).
5. **Código:** legibilidade, nomes, complexidade, duplicação, tratamento de erro, concorrência, performance nos caminhos quentes.
6. **Segurança, privacidade e operação:** triagem rápida. Confirmação é de security-testing e lgpd-privacy-review; operação é de operacao-e-pronto.
7. **Documentação:** o que mudou para quem consome (contrato, runbook, release notes).

## Regras de conduta
- Revise o código, não a pessoa. "Esta função não trata nulo" e não "você esqueceu".
- Explique o porquê. Um achado sem razão vira ordem; com razão, vira aprendizado.
- Diferencie o que bloqueia do que sugere (rótulos em `comentarios-convencionais.md`).
- Faça perguntas quando não souber. Pergunta não é acusação, e às vezes revela um defeito que você não via.
- Elogie o que está bem feito. Elogio específico ensina o padrão que o time deve repetir.
- Não bloqueie por preferência pessoal de estilo que o linter não cobre e que não afeta corretude nem manutenção.

## Quando parar e escalar
Mudança maior do que a revisão consegue cobrir (divida), divergência entre autor e revisor sobre design (escale ao tech lead, não decida por cansaço), código que contradiz a arquitetura (é AR, não comentário de revisão), e falta de contexto (volte à spec).
