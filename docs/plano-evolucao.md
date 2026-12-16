# Plano de evolução do harness

Este plano é para o dono do harness priorizar e abrir um PR por item. Cada item tem um critério de pronto verificável. Não há item que dependa de outro, exceto onde indicado.

## Decisões do dono (bloqueiam itens específicos)
| # | Decisão | Bloqueia |
|---|---|---|
| D1 | Versão do 2.4.0: aceitar como MINOR com exceção documentada, ou publicar como MAJOR (3.0.0) | PR-4 · **encaminhada em 2026-12-16:** exceção registrada em `docs/manutencao-release.md` (a 2.4.0 e a 2.5.0 já estão publicadas); vale a confirmação do dono no PR |
| D2 | Projeto piloto e stack alvo (linguagem, CI atual) | PR-3, PR-7 |
| D3 | Licença (LICENSE) com o jurídico | PR-12 |
| D4 | Time dono no CODEOWNERS e segundo dono | PR-12 |
| D5 | Modelo de publicação do plugin: PR para a `main` do plugin ou bot com permissão de push | PR-5 |
| D6 | Política de segurança gerenciada: quem implanta e em que dispositivos | PR-13 |

## PR-1: deixar a `main` verde
- Remover `.claude/hooks/guard.cmd` (o CHANGELOG 2.4.0 diz que foi removido).
- Remover `.claude.zip` da raiz.
- Renomear `.claude/skills/test-implementation/references/dubl\303\252s-por-fronteira.md` para um nome sem escape.
- No `harness-gates.yml`, trocar o passo "Harness não foi alterado fora do dono" por uma checagem que falha quando há mudança em `.claude/`, `CLAUDE.md` ou `.github/workflows/` sem aprovação de CODEOWNER. Hoje ele termina com `|| true` e nunca falha.
- **Pronto quando:** `harness-selftest` está verde em ubuntu, windows e macos na `main`, e o `harness-gates` roda sem erro de configuração.
- **Verificação:** `python scripts/run-all-tests.py` localmente e a aba Actions do GitHub.

## PR-2: proteção real da `main`
- Ação nas configurações do repositório, não em código: ruleset ou proteção clássica com PR obrigatório, aprovação de CODEOWNER, status check `harness-gates` e bloqueio de force push.
- **Pronto quando:** um `git push origin main` direto é recusado pelo GitHub, e a API do GitHub mostra a regra ativa.
- **Verificação:** `gh api repos/lrabottini/harness/rulesets` (ou o endpoint de proteção clássica) e um push de teste recusado.
- **Estado em 2026-12-16:** ruleset "proteção da main" ativo no repositório do harness (PR obrigatório com 0 aprovações, checks `gates`, `selftest (ubuntu-latest)` e `selftest (windows-latest)`, sem force push nem remoção, sem bypass). **Não feito:** aprovação de CODEOWNER (depende da D4: com um único mantenedor, exigir aprovação travaria o merge), o check do macOS (segue não bloqueante), o repositório do plugin, e o push de teste recusado (o guard impede o agente de tentar; o dono pode testar).

## PR-3: gate com comandos reais em um projeto
- Depende de D2.
- Preencher `commands` em `.claude/harness.config.json` para a stack escolhida e ajustar o passo de setup do `harness-gates.yml`.
- **Pronto quando:** `python scripts/gate.py --all` passa no CI do projeto piloto, sem nenhum comando "NÃO CONFIGURADO".
- **Verificação:** saída do gate e link do run verde.

## PR-4: versionamento
- Depende de D1.
- Se D1 for MAJOR: publicar 3.0.0 com seção "Migração" no CHANGELOG e um arquivo `docs/migracao-3.0.md` explicando a troca de `hooks.json` por `instalar-hooks.py`.
- Se D1 for exceção: registrar a exceção em `docs/manutencao-release.md` com a justificativa.
- **Pronto quando:** o CHANGELOG e o procedimento de release concordam sobre o número da versão.
- **Estado em 2026-12-16:** exceção registrada em `docs/manutencao-release.md`; o procedimento de release foi corrigido para PR e tag depois do merge.

## PR-5: ensaio do release automatizado
- Depende de D5.
- Testar `release-plugin.yml` com uma tag de ensaio (por exemplo `v0.0.0-ensaio`) num fork ou num repositório de teste. Se D5 for "PR", o workflow deve abrir PR em vez de push direto.
- **Pronto quando:** o workflow publica o plugin de ensaio e a tag aponta para o commit da `main` correta, sem erro.
- **Verificação:** o run verde e `git ls-remote` do repositório de teste.

## PR-6: Windows e macOS em runner real
- Remover `continue-on-error` do `harness-selftest.yml` depois que as duas plataformas ficarem verdes.
- Atualizar `docs/compatibilidade.md` com o que foi verificado em runner e o que não foi.
- **Pronto quando:** as três plataformas são verdes sem `continue-on-error`.

## PR-7: piloto com critérios de saída
- Depende de D2 e de PR-3.
- Antes de começar, registrar em `docs/piloto/criterios.md`: número de PRs, % de PRs com gates verdes na primeira tentativa, bloqueios de hook por semana, defeitos escapados e tempo de ciclo. Definir o que conta como sucesso e como medir.
- **Pronto quando:** o piloto roda com os critérios registrados e uma data de revisão.
- Só depois do piloto, calibrar `coverage_min`, `mutation_min`, o limite de 400 linhas e os prazos.

## PR-8: evals executados
- Rodar `evals/suites` e registrar os resultados em `evals/runs/`.
- **Pronto quando:** existe pelo menos um run registrado por suíte, com data, versão e resultado.

## PR-9: revisões de especialistas
- Acionar AppSec, DPO, SRE e arquitetura para revisar o conteúdo.
- Atualizar `review_status.py` com as revisões feitas.
- **Pronto quando:** a cobertura de revisões em `review_status.py` deixa de ser 0%.

## PR-10: métricas do próprio harness
- Coletar as métricas definidas em PR-7 (sem dados pessoais, conforme `docs/guardrails/lgpd-pii.md`) e publicar um relatório simples.
- **Pronto quando:** o relatório existe e é gerado por script.

## PR-11: cadeia de suprimento do plugin
- Gerar SBOM e checksum do plugin a cada tag, e publicar os dois junto da tag.
- Assinar o artefato, se D5 permitir.
- **Pronto quando:** a tag de release tem checksum e SBOM anexados.

## PR-12: continuidade e governança
- Depende de D3 e D4.
- Adicionar LICENSE, trocar o dono interino no CODEOWNERS por um time e um segundo dono, e ativar o canal de segurança descrito em `SECURITY.md`.
- Atualizar `docs/decisoes-pendentes.md` com o que foi decidido.
- **Pronto quando:** `governance_check.py` não lista mais itens de continuidade como abertos.

## PR-13: imposição fora da máquina do dev
- Depende de D6.
- Implantar a configuração gerenciada (`docs/guardrails/enforcement.md`) nos dispositivos definidos em D6.
- Documentar o risco residual aceito, com dono e prazo, no `docs/decisoes-pendentes.md`.
- **Pronto quando:** um dev sem permissão não consegue desligar o guard, e isso é testado.

## Ordem
PR-1 e PR-2 primeiro, porque tudo depende de uma `main` confiável. PR-3 e PR-7 são o centro do plano. PR-6, PR-8 e PR-9 podem rodar em paralelo a PR-3. PR-12 e PR-13 dependem de decisões fora da engenharia.
