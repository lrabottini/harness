---
name: code-review
description: Revisa a mudança como engenheiro staff, com independência do autor e análise de complexidade Big O (estimativa estática contra o contrato declarado e validação empírica por ajuste de modelos em caminho quente): contexto da spec, arquitetura e cenários antes do código; protocolo de ordem; comentários com rótulo e peso (bloqueador, alto, médio, sugestão, nit, pergunta, elogio); pré-triagem automática do diff para anti-gaming, padrões de código, tamanho e cadência; veredito coerente com os achados; e retroalimentação de todo escape para a fase que deveria tê-lo barrado. Use ao revisar diff, branch ou PR, antes de aprovar ou abrir PR, ao auditar código existente e quando pedirem "revisa", "avalia o código" ou "code review".
---
# Revisão de Código

## Fronteira
Esta skill é dona do **veredito de revisão** e da pré-triagem do diff (ver `docs/guardrails/agent-boundaries.md`). Não edita código: quem revisa aponta, o autor corrige. Não escreve testes, não executa suíte, não decide arquitetura (aponta AR), não decide base legal e não faz a análise de vulnerabilidade completa (encaminha para security-testing). Quem revisa não é quem escreveu.

## Procedimento
1. **Independência:** confirme que o revisor não é o autor. Em dúvida, escale ao tech lead.
2. **Contexto antes do código** (`references/protocolo-de-revisao.md`): spec da feature, arquitetura e premissas, cenários, execucao.md. Sem contexto, a revisão é opinião.
3. **Pré-triagem automática:** `python .claude/skills/code-review/scripts/review_check.py --feature-dir docs/specs/<f> --diff-file <patch> --autor <papel> --revisor <papel> --revisao docs/specs/<f>/evidence/revisao/REVISAO-NNN.md --root . --today AAAA-MM-DD`. Ela aponta supressão de aviso, async void, bloqueio assíncrono, espera fixa, SQL concatenado, consulta em laço, número mágico, limite de cobertura reduzido, teste desativado e tamanho.
4. **Leitura na ordem do protocolo:** escopo e intenção; design e funcionalidade; testes (`references/revisao-de-testes.md`); código (`references/checklists-por-linguagem.md`); segurança, privacidade e operação em triagem rápida; documentação.
5. **Comentários com rótulo** (`references/comentarios-convencionais.md`). Bloqueador e alto com proposta concreta e identificador REV-NNN.
6. **Taxonomia e origem** (`references/taxonomia-de-achados.md`): cada achado bloqueador ou alto declara a fase onde deveria ter sido pego.
7. **Relatório** em `evidence/revisao/REVISAO-NNN.md` (modelo em `templates/REVISAO.md`), com veredito, tempo, linhas revisadas, não revisado.
8. **Veredito coerente** (`references/severidade-e-veredito.md`): reprovado com bloqueador ou alto aberto; com ressalvas com médio aberto; aprovado sem bloqueio.
9. **Escapes:** cada bloqueador ou alto com origem anterior à revisão vira FAL com ACAO na fase de origem. A fase de origem revisa a regra dela (`docs/guardrails/retroalimentacao.md`).
10. **Portão:** `review_check.py` sem bloqueante. Ele confere independência, consistência do veredito, proposta de correção, não revisado, cadência, rótulos, evidência de execução e FAL dos escapes.

## Sugestões de correção
Bloqueador e alto precisam de mudança concreta que a feature-development implemente. A pré-triagem grava um rascunho com `--gerar-sugestoes evidence/revisao/sugestoes-REVISAO-NNN.md`; o revisor refina cada linha (o que muda, onde, e qual teste prova a correção) antes do envio. Formato:
`- SUG-NNN | rotulo: alto | local: arquivo:linha | mudança: <o que muda> | testes: <caso que falha antes e passa depois> | status: pendente`
Sugestão vaga ("a definir") é bloqueante; sugestão sem teste é importante. A implementação responde com `status: implementada` e `commit:`, ou `status: recusada` e `motivo:`. Ver `feature-development`.

## Big O
Funções em caminho de custo declaram a complexidade em `evidence/complexidade.md` (modelo em `templates/complexidade.md`, regras em `references/contrato-de-complexidade.md`). A revisão compara:
1. **Estática:** o estimador lê o diff com o contexto da função e calcula a classe (laços aninhados, varredura linear em laço, ordenação, concatenação, consulta por iteração, recursão). Classe acima da declarada é bloqueante em caminho quente.
2. **Empírica:** para caminho quente, a medição em paridade (pelo menos 4 tamanhos, faixa de 8 vezes, 5 execuções, ruído abaixo de 15%) é ajustada por `scripts/bigo_empirico.py`. Medição que contradiz a declaração é bloqueante.
3. **Limites:** a estática é hipótese (não conhece o tipo das coleções nem funções chamadas). Se as duas discordam, a medição vence e a discrepância vira pergunta ao autor.

Referências: `references/bigo-notacao.md`, `references/bigo-validacao-estatica-e-empirica.md`.

## Regras
- Revise o código, não a pessoa. Explique o porquê. Elogie o que está bem feito.
- Não aprove o que não entendeu.
- Não bloqueie por preferência de estilo que não afeta corretude nem manutenção.
- Anti-gaming é bloqueador: limite reduzido, teste desativado, asserção removida, supressão de aviso sem justificativa.
- Informação sensível encontrada na revisão (segredo, dado pessoal) não é copiada para o comentário: avisa a segurança.
- Mudança maior que a revisão consegue cobrir: divida antes de revisar.

## Metodologias
| Referência | Uso |
|---|---|
| `references/protocolo-de-revisao.md` | Ordem de análise, conduta, quando escalar (Google Engineering Practices) |
| `references/comentarios-convencionais.md` | Rótulos com peso (Conventional Comments) |
| `references/severidade-e-veredito.md` | Regra de decisão e escada de consequência |
| `references/taxonomia-de-achados.md` | Categoria, fase de origem e escape |
| `references/anti-gaming-e-antipadroes.md` | Anti-gaming e antipadrões (Fowler, Martin) |
| `references/revisao-de-testes.md` | Testes que provam e testes tautológicos |
| `references/checklists-por-linguagem.md` | C#, Java, TypeScript, Python, Go |
| `references/ferramentas-e-automacao.md` | O que automatizar e o que não |
| `references/tamanho-cadencia-e-metricas.md` | Tamanho, cadência, SLA e métricas (SmartBear, DORA) |
| `references/inspecao-formal-fagan.md` | Inspeção formal para mudança crítica (Fagan, Wiegers) |
| `references/independencia-e-etica.md` | Independência, papel de staff e ética |
| `references/metodologias-e-referencias.md` | Fontes e contribuição de cada uma |
| `references/bigo-notacao.md` | Classes, custo de operações e leitura da notação |
| `references/bigo-validacao-estatica-e-empirica.md` | Estimador estático, ajuste empírico e limites |
| `references/contrato-de-complexidade.md` | Declaração de custo e regras do contrato |

## Exemplos e testes
`examples/feature-exemplo/` (diff limpo, relatório com ressalva, escape com FAL, contrato de complexidade e medições em paridade), `examples/incompleto/` (diff com anti-gaming e antipadrões, relatório incoerente), `examples/test-review.sh` (18 casos) e `examples/test-bigo.sh` (10 casos de Big O: custo acima do declarado, caminho quente, recursão exponencial, medição contraditória, ausente e inconclusiva, declaração ilegível e busca binária sem alarme).

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `review_check.py` aponta autor e revisor iguais | Revisão sem independência | Peça outro revisor, ou um subagente com contexto limpo |
| Veredito contradiz os achados | Aprovação com bloqueador ou alto aberto | Recalcule: bloqueador ou alto aberto reprova; médio aberto aprova com ressalvas |
| Bloqueador sem sugestão de correção | Achado sem mudança proposta | Escreva a mudança concreta e o teste em `sugestoes-REVISAO-NNN.md` |
| PR grande demais | Mais de 20 arquivos ou 400 linhas | Divida em fatias antes de revisar |
| Medição de Big O inconclusiva | Faixa de n estreita ou ruído alto | Refaça com pelo menos 4 tamanhos, faixa de 8 vezes e 5 execuções por tamanho |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`). Todo escape que a revisão encontrou vira FAL com ACAO na fase de origem. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.

## Não faz
Edita código · aprova o próprio código · aprova com bloqueador ou alto aberto · bloqueia por preferência pessoal · copia segredo ou dado pessoal para comentário · decide arquitetura ou base legal · substitui security-testing ou lgpd-privacy-review.
