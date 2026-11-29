---
name: harness-feedback
description: Registra atrito do próprio harness como papercut estruturado, sem esperar virar falha, e tria os papercuts. Use sempre que uma instrução de skill falhar ou enganar, um verificador devolver resultado que contradiz a documentação ou o exemplo, um comando documentado for rejeitado, uma referência estiver desatualizada, o guard bloquear algo legítimo ou deixar passar algo indevido, ou quando você gastar várias tentativas contornando um erro do harness. Também para triar, agrupar e promover papercuts a falha (FAL) com ação (ACAO) na skill responsável.
---
# Feedback do Harness (papercuts)

## Fronteira
Esta skill é dona do **registro e da triagem do atrito** (ver `docs/guardrails/agent-boundaries.md`). Não corrige a skill, o verificador ou o guard: a correção entra por PR no dono do componente. Não decide a causa raiz (isso é da FAL). Papercut não substitui FAL: é o sinal barato que antecede a falha confirmada.

## Quando registrar
Registre quando **você** (agente ou pessoa) perdeu tempo por causa do harness, mesmo que tenha achado um contorno:
- um verificador rejeita o que a skill ou o exemplo dizem que é válido, ou aceita o que deveria rejeitar;
- um comando documentado falha, aponta para arquivo inexistente ou usa opção que não existe;
- uma instrução é ambígua e você teve de adivinhar;
- o guard bloqueou uma ação legítima, ou deixou passar uma ação que o `CLAUDE.md` proíbe.
Não registre preferência de estilo, dúvida de uso que a documentação responde, nem erro do próprio projeto.

## Procedimento
1. **Procure antes** um papercut igual: `python .claude/skills/harness-feedback/scripts/papercut_check.py --root . --listar`. Se existir, não crie outro; cite o número ao dono.
2. **Registre**: `python .claude/skills/harness-feedback/scripts/papercut_new.py --skill <skill|harness|hook|plugin> --componente <skill|verificador|hook|referencia|template|processo> --severidade <baixa|media|alta> --titulo "..." --tentei "..." --esperava "..." --aconteceu "..." --sugestao "..." --evidencia "arquivo:linha ou verificador e código de saída"`. O script reserva o número sozinho: nunca escolha o número nem crie o arquivo à mão.
3. **Continue a tarefa** com o contorno mais seguro. Não altere a skill, o verificador nem o guard para o contorno passar.
4. **Triagem (dono do harness, semanalmente):** mude `status` para `triada` e preencha `dono`; `duplicada` com `duplicata_de`; `descartada` com `motivo`.
5. **Promoção:** três papercuts abertos na mesma skill e componente, ou um de severidade alta confirmado, viram FAL com ACAO (`templates/FAL.md`, `templates/ACAO.md`). Só então `status: promovida` com `promovida_para: FAL-NNN`.
6. **Resolução:** quando a correção estiver publicada, `status: resolvida` com `resolvida_em: <versão ou commit>`.
7. **Verifique**: `python .claude/skills/harness-feedback/scripts/papercut_check.py --root . --today AAAA-MM-DD`.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `papercut_new.py` recusa o registro por segredo ou dado pessoal | O texto contém um valor sensível | Reescreva descrevendo sem o valor (ex.: "chave de API em Config.cs:7") e rode de novo |
| `papercut_new.py` falha após 20 tentativas | Pasta sem permissão de escrita, ou criações simultâneas demais | Confira a permissão de `docs/retro/papercuts/` e repita; não crie o arquivo à mão com número escolhido |
| `papercut_check.py` diz que a skill não existe | Nome digitado errado | Use o nome exato da pasta em `.claude/skills/`, ou `harness`, `hook`, `plugin` |
| `papercut_check.py` diz que a promoção aponta para FAL inexistente | A FAL ainda não foi criada | Crie a FAL e a ACAO antes de mudar o status para `promovida` |
| O mesmo atrito reaparece depois de `resolvida` | A correção não cobriu a causa, ou a versão publicada é anterior | Abra novo papercut citando o antigo e promova a FAL com teste de regressão |

## Metodologias
| Referência | Uso |
|---|---|
| `references/formato-e-ciclo-do-papercut.md` | Campos, estados e por que o formato é fixo |
| `references/triagem-e-promocao-para-fal.md` | Regras de triagem, agrupamento e promoção |
| `references/o-que-nao-registrar.md` | Privacidade, segredo e o que fica fora |
| `references/sinais-e-metricas-de-atrito.md` | Métricas de fluxo do feedback, sem avaliar pessoas |
| `scripts/papercut_new.py` | Cria o papercut com número reservado de forma atômica |
| `scripts/papercut_check.py` | Confere formato, promoção, idade e recorrência |
| `examples/projeto-completo/`, `examples/projeto-incompleto/` | Casos que passam e que reprovam |
| `examples/test-papercut.sh` | Teste reproduzível |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`). Falha do próprio mecanismo de feedback (papercut perdido, número duplicado, triagem que nunca acontece) vira FAL com ACAO nesta skill. Ver `docs/guardrails/retroalimentacao.md`.

## Não faz
Corrige skill, verificador ou guard · escolhe o número do papercut ou cria o arquivo à mão · registra segredo, dado pessoal ou conteúdo de prompt · descarta papercut sem motivo · promove a FAL sem a FAL existir · avalia desempenho de pessoas a partir dos papercuts.
