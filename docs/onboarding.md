# Onboarding: sua primeira hora com o harness

Todos começam igual: `python scripts/doctor.py` sem falhas. Depois, por papel:

## Dev
1. Peça a feature ao Claude do jeito que você pediria a um colega: o `sdlc-flow` conduz as fases e para nos portões humanos (G1, G2, G7). Você aprova os portões; o agente nunca aprova.
2. Se um verificador reprovar, leia a mensagem: ela diz quem precisa responder e por quê. Corrija a causa; **nunca edite o gate, um limite ou um teste para passar.**
3. Se o harness atrapalhar (instrução que falha, verificador que erra, guard que bloqueia algo legítimo), registre com a skill `harness-feedback` e siga. Não altere o harness.
4. Nunca coloque segredo ou dado pessoal real em prompt, código ou arquivo.

## Tech lead e arquiteto
Você aprova G2 (arquitetura). Leia o `03-architecture.md` e as decisões (ADR): cada uma tem reversibilidade. Aprovador é pessoa de papel real, nunca o agente.

## QA
Os cenários (`04-test-scenarios.md`) vêm da especificação, com oráculo concreto. Você revisa a cobertura e a execução (`test-execution`): cobertura, mutação e estabilidade. Teste instável vai para quarentena com ticket e prazo de 14 dias.

## DPO e jurídico
Você decide base legal, RIPD e a comunicação à ANPD. O harness exige a decisão **registrada** e não a toma por você. Seus insumos: `06-lgpd.md` (inventário por campo, cópias, retenção) e o registro de incidente (`incident-response`).

## SRE e operação
Incidente: `incident_new.py` na hora, severidade maior na dúvida, mitigar antes de investigar, postmortem sem culpa. O agente **não opera produção**; você executa e ele registra e acompanha as ações.

## Mantenedor do harness
Leia `CONTRIBUTING.md` e `docs/manutencao-release.md`. Mudança entra por PR; o plugin é gerado, nunca editado.

## Adoção: como saber se está funcionando
- `python scripts/skill_usage_report.py --trace <harness-trace.jsonl>`: quais skills são carregadas e se o verificador roda depois (por equipe, nunca por pessoa).
- `python .claude/skills/harness-feedback/scripts/papercut_check.py --root .`: atrito aberto, por skill.
- `python scripts/skill_eval.py --todas --runs evals/runs`: se o agente aciona as skills e segue o procedimento (`evals/README.md`).
- `python .claude/skills/incident-response/scripts/incident_check.py --root . --metricas`: detecção e restauração.
Não compare pessoas com nenhum desses números.
