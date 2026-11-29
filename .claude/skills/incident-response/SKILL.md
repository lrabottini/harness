---
name: incident-response
description: Conduz o incidente de produção do registro ao pós-incidente: declara com severidade e classe, registra linha do tempo, mitigação, comunicação e decisão do DPO quando há dado pessoal, trata a mudança emergencial com revisão posterior, exige postmortem sem culpa com ações de prevenir, detectar e mitigar, e devolve a causa à fase que deixou passar (FAL e ACAO). Verifica tudo com incident_check.py e calcula tempo de detecção e de restauração. Use quando houver indisponibilidade, degradação, vazamento, exposição de dado pessoal, credencial exposta ou perda de dados em produção, ao escrever ou cobrar postmortem, e ao medir confiabilidade.
---
# Resposta a Incidentes

## Fronteira
Esta skill é a **única dona do registro de incidente e do postmortem** (`docs/incidentes/INC-NNN.md`; ver `docs/guardrails/agent-boundaries.md`). Ela coordena, mas não decide o que é de outro dono: a **comunicação à ANPD e aos titulares é do DPO e do jurídico** (a skill exige a decisão registrada); a **vulnerabilidade é da `security-testing`** (VULN-NNN); a **correção do código é da `feature-development`**; a revisão posterior é da `code-review`. **O agente não opera produção** (o guard bloqueia): apoia na análise de logs fornecidos, no registro, na linha do tempo, no rascunho do postmortem e no acompanhamento das ações. Quem executa na produção é a operação humana.

## Procedimento
1. **Declare logo.** `python .claude/skills/incident-response/scripts/incident_new.py --titulo "..." --severidade SEV1..SEV4 --classe <classe> --servico <nome> --comandante "<papel>" --impacto "..." --dados-pessoais sim|nao --inicio AAAA-MM-DDTHH:MM --detectada-por <origem>`. Na dúvida entre duas severidades, escolha a maior (`references/severidade-e-classificacao.md`). Use papéis, nunca nomes de pessoa.
2. **Mitigue antes de investigar** (a operação humana): flag, reversão, desvio (`references/mitigar-primeiro.md`). Registre `mitigacao` e `acao_mitigacao` só quando o indicador voltar ao normal; mude o `status` para `mitigado`.
3. **Comunique** na cadência combinada e registre na tabela de comunicações (`references/comunicacao-durante-o-incidente.md`). Se há dado pessoal: informe o DPO no mesmo dia (`dpo_informado_em`) e registre a decisão em `anpd` (`references/incidente-de-privacidade-art48.md`). Se é segurança: preserve evidência e aponte a VULN (`references/incidente-de-seguranca.md`).
4. **Resolva.** Preencha `resolucao` e `causa_resumo`; `status: resolvido`. Se a correção foi emergencial: `mudanca_emergencial: sim`, `correcao` e `revisao_posterior_em` em até um dia útil (`references/mudanca-emergencial-e-revisao-posterior.md`).
5. **Postmortem sem culpa** em até 5 dias (SEV1) ou 10 (SEV2), com as seis seções e ações de prevenir, detectar e mitigar, cada uma com dono (papel) e prazo (`references/postmortem-sem-culpa.md`, `references/acoes-e-verificacao.md`).
6. **Devolva a causa à fase de origem.** Se o problema deveria ter sido barrado numa fase, preencha `origem` e crie a FAL e a ACAO (`templates/FAL.md`, `templates/ACAO.md`), ligando-as no campo `fal`.
7. **Feche** com `python .claude/skills/incident-response/scripts/incident_check.py --root . --today AAAA-MM-DD` sem bloqueante, e só então `status: fechado`.
8. **Meça** todo mês: `incident_check.py --root . --metricas` (`references/metricas-de-incidente.md`).

## O que bloqueia o fechamento
Campo obrigatório ausente · datas fora de ordem · mitigação sem ação · SEV1 ou SEV2 sem postmortem completo, sem ação de prevenir ou sem comunicação · ação sem dono e prazo · dado pessoal sem DPO informado ou sem decisão sobre a ANPD (ou decisão "em avaliação") · origem numa fase sem FAL existente · mudança emergencial sem registro ou sem revisão posterior · segredo ou dado pessoal no arquivo.
Pendências importantes: linguagem de culpa, erro humano como causa raiz, ação vencida, prazo do postmortem vencido, incidente grave aberto há mais de 24 horas, segurança sem VULN, linha do tempo curta.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `incident_new.py` recusa o registro por segredo ou dado pessoal | O título ou o impacto traz o valor | Descreva sem o valor (ex.: "CPFs expostos em log") e rode de novo |
| `incident_check.py` aponta datas fora de ordem | O início do impacto foi estimado depois da detecção, ou a mitigação foi registrada antes | Reconstrua o início pela linha do tempo e pelos logs; o início nunca é posterior à detecção |
| O verificador pede decisão sobre a ANPD e o DPO ainda não decidiu | A avaliação está em andamento | Registre `em avaliação até AAAA-MM-DD` com o prazo combinado; não feche o incidente até haver decisão |
| O postmortem é recusado por linguagem de culpa ou erro humano | A causa foi descrita como falha de uma pessoa | Reescreva pelo que no sistema permitiu o erro: validação, revisão, teste ou alerta que faltou |
| A FAL pedida não existe | A fase de origem ainda não registrou a falha | Crie a FAL e a ACAO com `templates/FAL.md` e `templates/ACAO.md` antes de fechar |
| A mudança emergencial passou sem revisão | Faltou revisor no plantão | Agende a revisão posterior com `code-review` em até um dia útil e registre `revisao_posterior_em` |

## Metodologias
| Referência | Uso |
|---|---|
| `references/severidade-e-classificacao.md` | SEV1 a SEV4, classes e quem é acionado |
| `references/papeis-e-comando.md` | Comandante, operação, comunicação, escriba e DPO |
| `references/mitigar-primeiro.md` | Alavancas de mitigação e preservação de evidência |
| `references/comunicacao-durante-o-incidente.md` | Cadência, fonte única e modelo de atualização |
| `references/postmortem-sem-culpa.md` | Estrutura e escrita sem culpa |
| `references/acoes-e-verificacao.md` | Prevenir, detectar, mitigar; dono, prazo e eficácia |
| `references/metricas-de-incidente.md` | Detecção, restauração e cuidados com média |
| `references/incidente-de-seguranca.md` | Fases do NIST SP 800-61 e ISO/IEC 27035 |
| `references/incidente-de-privacidade-art48.md` | O que a equipe registra e o que é do DPO |
| `references/mudanca-emergencial-e-revisao-posterior.md` | ITIL: o que a pressa pula e o que nunca pula |
| `scripts/incident_new.py`, `scripts/incident_check.py` | Criação atômica e verificação |
| `examples/projeto-completo/`, `examples/projeto-incompleto/`, `examples/test-incident.sh` | Casos que passam, que reprovam e o teste |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`). Todo incidente que escapou de uma fase vira FAL com ACAO nessa fase; falha do próprio processo de incidente (declaração tardia, postmortem que nunca sai, ação que nunca fecha) vira FAL nesta skill. Ver `docs/guardrails/retroalimentacao.md`. Atrito durante o uso (campo que o verificador cobra e não faz sentido, instrução ambígua) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.

## Não faz
Opera produção · decide comunicar ou não à ANPD · aprova a decisão do DPO · registra nome de pessoa, segredo ou dado pessoal · atribui culpa a pessoas · fecha incidente SEV1 ou SEV2 sem postmortem · aceita ação sem dono e prazo · corrige a vulnerabilidade ou o código (são de outros donos).
