---
name: feature-development
description: Implementa a feature (green) como engenheiro staff, questiona a arquitetura por AR quando a evidência de implementação a contradiz, em fatias verticais pequenas, seguindo a spec e a arquitetura aprovadas e os testes vermelhos: controla o raio de impacto e a reversibilidade, detecta desvio da spec por CR, aplica padrões de contrato, migração expand/contract, flags, erros, logs e segurança, e verifica o diff com dev_check.py antes do PR. Use na fase de implementação, ao codar, corrigir bug ou refatorar, e sempre que for alterar código de produção. Não implementa demanda sem feature aprovada.
---
# Desenvolvimento de Feature

## Fronteira
Esta skill é dona do **código de produção** da feature (ver `docs/guardrails/agent-boundaries.md`). Não altera a spec nem a arquitetura: se a realidade diverge, abre CR (spec) ou AR (arquitetura) e para a fatia afetada. Não escreve testes (test-implementation), não define cenários (test-scenarios), não executa a suíte (test-execution) e não altera o harness, o CI ou o gate.

## Pré-condições (verificadas pelo dev_check.py)
- `STATUS.md` com G0, G1 e G2 aprovados por pessoa, com aprovador e data.
- Feature em `docs/specs/<ticket>-<slug>/`. Análise de demanda sem feature **não gera código**: ver `references/demanda-vs-feature.md`.
- Testes vermelhos existentes, com `evidence/red.txt`.
- Branch `feat/`, `fix/`, `chore/`, `refactor/` ou `test/` com o ticket. Nunca em branch protegida.
- `evidence/escopo-arquivos.txt` com o escopo declarado (modelo em `templates/escopo-arquivos.txt`).

## Juízo antes de codar
Antes de cada fatia, decida por escrito (ver `references/juizo-de-staff.md`):
1. **Raio de impacto:** quem é afetado se der errado.
2. **Reversibilidade:** quanto tempo leva para reverter. Sem reversão, exige flag, passo separado ou aprovação explícita.
3. **O que não fazer:** o vizinho que você vai ver e não vai tocar nesta fatia.
4. **Escalar se:** a spec está ambígua no ponto que o código decide, o código contradiz a arquitetura, ou a fatia exige contrato, migração destrutiva ou dado pessoal novo.

## Ciclo por fatia
1. Escolha a próxima fatia vertical do plano em `03-architecture.md`. Pequena o bastante para revisar em uma sessão.
2. **Refatoração antes do comportamento.** Se a área precisa de estrutura nova, faça a refatoração em commit próprio, com testes verdes e sem mudança de comportamento (ver `references/refatoracao-e-mikado.md`).
3. Implemente o **mínimo** que o teste da fatia exige. Nada além da spec.
4. Rode a suíte local e o gate rápido: `python scripts/gate.py --quick` (o gate usa o mesmo Python que o executa; o nome do comando varia por sistema, veja `docs/instalacao.md`). Não avance com falha.
5. **Autoleitura do diff** como revisor cético (ver `references/juizo-de-staff.md`). Só depois pede revisão.
6. Commit atômico em Conventional Commits, citando RF, RN ou CEN: `feat(pedido): rejeita cancelamento de pedido enviado (RF-001, CEN-002)`.
7. Ao fim da fatia, rode `python .claude/skills/feature-development/scripts/dev_check.py --feature-dir docs/specs/<feature> --base <branch-base>`. Só abre PR com código 0.

## Padrões que se aplicam a toda fatia
- **Contrato:** mudança de contrato segue `references/contratos-e-compatibilidade.md`. Quebra exige ADR e versão nova.
- **Migração:** expand/contract em etapas separadas (`references/migracoes-expand-contract.md`). Alteração destrutiva só com `harness:contract-approved ADR-xxx`.
- **Mudança de comportamento visível:** atrás de flag com data de remoção (`references/flags-e-rollout.md`).
- **Erro e log:** modelo de erro com `code` estável e `correlation_id`; log estruturado; sem `print` e sem dado pessoal (`references/erros-e-logs.md`).
- **Segurança:** os controles de `references/padroes-seguranca-codigo.md` são padrão, não opcional.
- **Privacidade:** colete o mínimo; mascare PII em log, erro e métrica; campos da classe pessoal ou sensível seguem a spec.
- **Dependências:** não adicionar sem aprovação; versão fixada; licença e CVE checadas.
- **Código comentado, `TODO` e `FIXME` só com ticket.** Pendência sem ticket não existe.

## Evolução da arquitetura
A arquitetura foi aprovada com as informações do G2. Quando a implementação produz evidência que a contradiz, você **questiona** por AR; a arquitetura **decide** (ver `references/evolucao-arquitetural.md`).

Gatilhos: premissa refutada (PRE-xxx); medição que contraria QAS ou CAP; fitness function falhando (FF-xxx); dependência nova; ponto de integração não desenhado; restrição descoberta; volume ou formato diferente do previsto; componente que não cabe no desenho.

Passos:
1. Registre a evidência (teste, medição, arquivo:linha, log). Sem evidência não há AR.
2. Abra `docs/specs/<feature>/changes/AR-NNN.md` (modelo em `templates/AR.md`), com status `aberto`.
3. Pause a fatia afetada. Fatias independentes podem seguir, com o pendente documentado.
4. Espere a decisão da arquitetura: aceito (com nova versão de 03 ou ADR), recusado ou aceito com ressalva. Retome só com a decisão registrada no AR e no STATUS.
5. Nunca implemente a alternativa mais provável "para não atrasar", e nunca feche o AR você mesmo.

Ao fim de cada fatia, atualize `evidence/premissas.md` com o status de cada PRE-xxx (`confirmada`, `refutada` ou `nao verificada`). Premissa refutada sem AR bloqueia o merge.

## Desvio da spec
Se a realidade diverge do aprovado: pare a fatia afetada, abra CR com evidência (`templates/CR.md`, regras em `references/desvios-e-cr.md`), e espere a decisão do dono. Não implemente o desvio, não ajuste o teste para acomodá-lo, e não atualize a spec você mesmo.

## Pronto para operação
Antes da entrega, o checklist de `references/operacao-e-pronto.md`: observabilidade, alerta, runbook, rollback validado em paridade e kill switch quando houver mudança de comportamento.

## Sugestões da revisão
A revisão entrega `evidence/revisao/sugestoes-REVISAO-NNN.md`. Cada sugestão é uma mudança a implementar. Para cada uma, responda no próprio arquivo: `status: implementada` com `commit: <hash>` (e o arquivo mudado deve estar no diff), ou `status: recusada` com `motivo:`. Sugestão pendente de bloqueador ou alto impede o merge; médio pendente é importante. Verifique com `dev_check.py --sugestoes <arquivo>`. A recusa é decisão registrada, não silêncio.

## Pull request
A descrição tem: o que muda e por quê, referência à spec (RF, RN, CEN), raio de impacto, plano de reversão, o que **não** foi feito e por quê, e dúvidas em aberto. Tamanho: no máximo 20 arquivos e 400 linhas, ou divida em fatias.

## Verificação
`python .claude/skills/feature-development/scripts/dev_check.py --feature-dir docs/specs/<feature> --base <branch>`

O checador confere: pré-condições e portões; branch protegida e nome da branch; Conventional Commits com referência; escopo declarado; caminhos do harness alterados pela feature; asserção removida de teste; teste desativado sem ticket; exceção engolida; TODO sem ticket; código comentado; log não estruturado; dado pessoal em log; PII ou segredo no conteúdo; migração destrutiva; quebra de contrato sem ADR; flag sem data de remoção; tamanho do PR; CR aberto; AR aberto; premissa refutada sem AR; fitness function falhando sem AR; dependência nova sem ADR; ponto de integração sem AR.

Ele não executa código e não substitui o gate nem o code-reviewer. Ele pega o que é verificável no diff e as violações que a equipe não deveria deixar passar.

## Portão G5
Só pede revisão com `dev_check.py` sem bloqueante e com o gate rápido verde. Ressalvas (importante) precisam de resposta escrita no PR antes da revisão.

## Referências e exemplos
| Arquivo | Uso |
|---|---|
| `references/juizo-de-staff.md` | Quando parar, escalar, recusar e como fatiar |
| `references/refatoracao-e-mikado.md` | Refatoração segura e grafo Mikado |
| `references/contratos-e-compatibilidade.md` | Quebra x compatível, versão e deprecação |
| `references/migracoes-expand-contract.md` | Migração em três etapas reversíveis |
| `references/flags-e-rollout.md` | Ciclo de vida da flag e kill switch |
| `references/erros-e-logs.md` | Modelo de erro RFC 9457 e log estruturado |
| `references/padroes-seguranca-codigo.md` | Controles de código obrigatórios |
| `references/demanda-vs-feature.md` | Quando o código pode ser escrito |
| `references/evolucao-arquitetural.md` | Gatilhos, AR e revisão de premissas durante a implementação |
| `references/desvios-e-cr.md` | Processo de desvio e CR |
| `references/operacao-e-pronto.md` | Checklist de prontidão operacional |
| `scripts/dev_check.py` | Checagem do diff contra spec, escopo e regras |
| `examples/feature-exemplo/` | Feature de referência com STATUS e escopo |
| `examples/mudanca-completa.patch` e `mudanca-incompleta.patch` | Exemplo aprovável e exemplo com violações |
| `examples/test-dev-check.sh` | Teste reproduzível com 19 casos |
| `templates/escopo-arquivos.txt`, `templates/CR.md` e `templates/AR.md` | Modelos de escopo, CR e AR |

## Não faz
Escreve testes · define o que o sistema deve fazer · altera spec sem CR · decide arquitetura (só questiona por AR) · implementa sem feature aprovada · altera harness, CI ou gate · fecha CR · faz merge.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `dev_check.py` aponta arquivo fora do escopo | Escopo não declarado ou mudança escondida | Declare o escopo em `evidence/escopo-arquivos.txt` com aprovação, ou separe a mudança em outro PR |
| CR ou AR aberto bloqueia o merge | Mudança de spec ou questionamento de arquitetura sem decisão | Pause a fatia afetada, aguarde a decisão do dono e registre-a no próprio CR ou AR |
| Migração destrutiva bloqueada | DROP ou RENAME numa etapa só | Divida em expand, migrate e contract; a etapa contract exige `harness:contract-approved ADR-xxx` |
| O gate rápido falha | Lint, tipos, unitário ou segredo | Corrija a causa; nunca edite o gate, o limite ou o teste para passar |
| Sugestão da revisão pendente | Bloqueador ou alto sem resposta | Responda `implementada` com commit, ou `recusada` com motivo, no arquivo de sugestões |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.
