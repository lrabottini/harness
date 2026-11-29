---
name: lgpd-privacy-review
description: Transforma a LGPD em controles de engenharia verificáveis: inventário por campo e por fluxo com cada cópia de dado, retenção executada e testada, direitos do titular como capacidades, consentimento com prova, decisão automatizada com revisão humana, operadores e transferência com mecanismo, anonimização testada, LINDDUN, gatilhos de RIPD, verificados por privacy_check.py; o incidente em si é da incident-response. Use sempre que a feature coletar, armazenar, logar, exportar ou compartilhar dado pessoal (CPF, e-mail, saúde, biometria, menores, localização), criar esquemas, eventos, analytics ou integrações com IA, e ao tratar LGPD, PII, consentimento, anonimização, RIPD ou incidente.
---
# Revisão de Privacidade / LGPD

## Fronteira
Esta skill é dona do **controle técnico de privacidade**: que o controle existe, é executado e é provado por teste (ver `docs/guardrails/agent-boundaries.md`). Não dá parecer jurídico. Base legal, interpretação, decisão sobre RIPD, comunicação à ANPD e aprovação de sensível ou de menor são do DPO e do jurídico, e a skill exige que estejam registrados. A classe de cada campo é proposta pela spec-writing e validada aqui.

## Modos
- **Design (antes de codar):** inventário por campo e por fluxo, bases, retenção, direitos e gatilhos de RIPD. Entra no G2 como insumo da arquitetura.
- **Código (antes do PR):** confere os controles implementados, os testes PRV-xxx e o diff (logs com dado pessoal, cópias novas).
- **Incidente:** conduzido pela skill `incident-response`, que é a dona do registro. Esta skill fornece o conhecimento do art. 48 (`references/incidente-privacidade-art48.md`) e os controles que evitam o incidente.

## Procedimento
1. **Inventário por campo** em `06-lgpd.md` (modelo em `templates/06-lgpd.md`): classe, finalidade, base legal (art. 7º, ou art. 11 para sensível), retenção. Metodologia: `references/base-legal-lgpd.md`.
2. **Inventário por fluxo e cópias:** cada campo em cada lugar onde está, com retenção própria, mecanismo de eliminação e teste. A cópia nunca guarda mais que o campo. `references/inventario-por-fluxo.md` e `references/retencao-verificavel.md`.
3. **Direitos do titular:** os nove do art. 18 como capacidades, com endpoint ou processo e teste PRV-DIR-NN. Negar exige justificativa do jurídico. `references/direitos-do-titular-capacidades.md`.
4. **Consentimento:** só quando é a base, com versão, canal, prova e revogação. `references/consentimento-e-prova.md`.
5. **Decisão automatizada:** critérios informados e revisão humana com poder de mudar o resultado. `references/decisao-automatizada-art20.md`.
6. **Operadores e transferência:** contrato para cada operador; mecanismo do art. 33 para cada transferência internacional; cuidado com modelo de IA. `references/operadores-e-transferencia.md`.
7. **Pseudonimização e anonimização:** técnica, reversibilidade, risco e teste de reidentificação. Anonimização reversível é pseudonimização. `references/pseudonimizacao-anonimizacao.md`.
8. **LINDDUN por fluxo** com controle e teste por ameaça. `references/linddun-privacidade.md`.
9. **Gatilhos de RIPD:** dado sensível, de menor, decisão automatizada, IA ou larga escala. Presente, o RIPD é obrigatório antes do tratamento (modelo em `templates/RIPD.md`, metodologia em `references/ripd-iso29134.md`).
10. **Privacy by design:** os sete princípios e os padrões de desenho com evidência. `references/privacy-by-design-e-padroes.md`.
11. **Testes:** cada PRV-xxx citado existe em `tests/privacidade/` e roda com massa sintética. Dado pessoal em teste é bloqueante (scanner da harness).
12. **Incidente:** se houver, acione a skill `incident-response`: ela registra, exige a decisão do DPO e devolve a causa à fase de origem. Aqui, o que evita o incidente (cópias, retenção, logs) e o conhecimento do art. 48 em `references/incidente-privacidade-art48.md`.
13. **Registro de atividades (art. 37)** atualizado e referenciado. `references/registro-atividades-art37.md`.
14. **Ferramentas** de descoberta e verificação: `references/ferramentas-e-descoberta.md`.
15. **Portão:** `python .claude/skills/lgpd-privacy-review/scripts/privacy_check.py --feature-dir docs/specs/<feature> --root . --tests tests --diff-file <patch> --today AAAA-MM-DD`.

## O que bloqueia
Campo sem classe, finalidade, base ou retenção válidas · sensível ou de menor sem aprovação do DPO · cópia sem mecanismo, sem teste ou com prazo maior que o do campo · direito não atendido sem justificativa ou sem teste · consentimento sem prova · decisão automatizada sem revisão humana · transferência internacional sem mecanismo · operador sem contrato · anonimização reversível ou sem teste · gatilho de RIPD sem RIPD concluído · dado pessoal em log ou em teste.

## Metodologias
| Referência | Uso |
|---|---|
| `references/base-legal-lgpd.md` | LGPD por artigo e quem decide o quê |
| `references/inventario-por-fluxo.md` | Campo, fluxo e cópia |
| `references/retencao-verificavel.md` | Prazo com mecanismo e teste |
| `references/direitos-do-titular-capacidades.md` | Art. 18 como capacidade |
| `references/consentimento-e-prova.md` | Consentimento com prova |
| `references/decisao-automatizada-art20.md` | Art. 20 |
| `references/operadores-e-transferencia.md` | Operador, subprocessador, art. 33 |
| `references/pseudonimizacao-anonimizacao.md` | Técnicas e teste de reidentificação |
| `references/ripd-iso29134.md` | Gatilhos e estrutura do RIPD |
| `references/linddun-privacidade.md` | Ameaças de privacidade por fluxo |
| `references/privacy-by-design-e-padroes.md` | Sete princípios, padrões de Hafiz, ISO 29100, 27701, NIST PF |
| `references/incidente-privacidade-art48.md` | Conhecimento do art. 48; o fluxo do incidente é da `incident-response` |
| `references/registro-atividades-art37.md` | Registro vivo |
| `references/ferramentas-e-descoberta.md` | Presidio, Macie, DLP, OpenMetadata, ARX |

## Exemplos e testes
`examples/feature-exemplo/` (06 completo, testes PRV e registro de atividades), `examples/incompleto/` (06 com lacunas), e `examples/test-privacy.sh` (25 casos: exemplo completo passa, incompleto reprova, cada quebra plantada é detectada).

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `privacy_check.py` aponta campo pessoal sem cópias mapeadas | Cópias (log, backup, fila, terceiro) não listadas | Liste cada cópia na seção Cópias com retenção, mecanismo de eliminação e teste PRV-RET |
| Cópia com retenção maior que a do campo | Prazo da cópia não alinhado | Reduza a retenção da cópia ou justifique com o jurídico |
| Dado sensível ou de menor sem aprovação do DPO | Revisão humana pendente | Registre `DPO: aprovado em AAAA-MM-DD` na seção do DPO; o agente não aprova |
| Gatilho de RIPD sem RIPD concluído | Alto risco sem avaliação | Conclua o RIPD (`templates/RIPD.md`) antes do tratamento |
| Operador sem contrato ou transferência sem mecanismo | Contrato ou art. 33 pendente | Registre o contrato e o mecanismo da transferência com o jurídico |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`). Toda falha de privacidade que a fase deveria ter pego vira FAL com ACAO nesta skill. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.

## Não faz
Conduz incidente (é da `incident-response`) · dá parecer jurídico · decide base legal, RIPD ou comunicação à ANPD · aprova dado sensível ou de menor no lugar do DPO · nega direito por conta própria · trata dado real em teste · marca anonimização sem teste de reidentificação.
