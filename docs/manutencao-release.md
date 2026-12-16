# Manutenção e release do harness

Para quem mantém o harness (`lrabottini/harness`). Os comandos valem em Windows, macOS e Linux (barras `/` funcionam em todos).

## Regras
1. **Fonte única:** este repositório. O plugin (`lrabottini/harness-plugin`) é gerado dela; nunca edite o plugin à mão.
2. **Nada direto na `main`:** toda mudança entra por branch e PR. A `main` do harness tem um ruleset ativo (PR obrigatório, checks `gates`, `selftest (ubuntu-latest)` e `selftest (windows-latest)`, sem force push nem remoção). Confira com `gh api repos/lrabottini/harness/rulesets`. O repositório do plugin ainda não tem proteção.
3. **Versão semântica:** MAJOR para quebra de uso, MINOR para funcionalidade nova, PATCH para correção.
4. **Antes do PR:** `python scripts/run-all-tests.py` sem falha.
5. **Sem atalhos:** não desligue o guard, não edite o gate para passar, não reescreva o histórico publicado.

## Exceção de versionamento: 2.4.0 (decisão D1)
A 2.4.0 trocou o registro dos hooks do plugin (`hooks.json`, forma shell) pelo `instalar-hooks.py` (forma exec) e removeu o `guard.cmd`. Quem usava a 2.1.x precisa rodar o instalador para o guard voltar a valer: isso é uma quebra de uso, e pela regra 3 pediria MAJOR (3.0.0). Foi publicada como **MINOR**, com esta exceção registrada.
- **Por que se aceita:** a quebra foi corrigida antes de qualquer adoção fora do dono do harness. A fonte não tinha tag, o plugin só tinha as tags `v2.1.5` e `v2.1.6` (28/11/2026), e o `doctor.py` avisa quando o guard não está instalado. A 2.4.0 e a 2.5.0 já estão publicadas e não se republicam: mudar o número agora quebraria quem as instalou.
- **A confirmar pelo dono no PR que mesclar este texto:** que não há usuário externo da 2.1.x que dependa do comportamento antigo. Se houver, o aviso de migração deve ir ao CHANGELOG.
- **Daqui em diante vale a regra 3 sem exceção:** mudança que obriga o usuário a agir diferente (reinstalar hooks, mudar configuração, trocar comando) é MAJOR, com seção "Migração" no CHANGELOG.

## Mudança na fonte
    git checkout main && git pull origin main
    git checkout -b feature/nome-da-mudanca
    # edite e rode: python scripts/run-all-tests.py
    git add -A && git commit -m "feat: descrição" && git push -u origin feature/nome-da-mudanca
Abra o PR e faça o merge depois da revisão (`CODEOWNERS`).

## Publicação do plugin (cada release)
Depois do merge, na `main` atualizada. Os exemplos usam a versão `2.4.0`: **troque pela versão do seu release** (SemVer, sem o `v`; a tag leva o `v`). O gerador recusa qualquer valor que não seja SemVer, para que um placeholder nunca vire a versão publicada.

    python scripts/gerar-plugin.py --versao 2.4.0 --saida ../harness-plugin
    cd ../harness-plugin
    git checkout -b release/2.4.0
    git status
    git add -A && git commit -m "chore: plugin 2.4.0"
    git push -u origin release/2.4.0
Abra o PR do plugin e faça o merge. **Só depois do merge** crie a tag, apontando para o commit do merge:

    git checkout main && git pull --ff-only
    git tag -a v2.4.0 -m "plugin 2.4.0"
    git push origin v2.4.0

O gerador preserva o `.git` da pasta de saída e recusa `.mcp.json` e skill perdida. Antes do commit, confira com `git status` e `git diff --stat` que só mudaram arquivos do plugin e que `plugin.json` e `marketplace.json` trazem a versão do release; se o push for recusado, pare e não force. Confirme a tag no remoto com `git ls-remote --tags origin`.

## Atualização em cada máquina
    claude plugin marketplace update harness-lrabottini
    claude plugin update harness@harness-lrabottini
    python harness-plugin/instalar-hooks.py --escopo usuario
Depois `/reload-plugins` numa sessão aberta, e `python harness-plugin/doctor.py`.

## Checklist de release
- [ ] `python scripts/run-all-tests.py` sem falha, e o CI (`harness-selftest`) verde nos três sistemas.
- [ ] `python scripts/governance_check.py` e `python scripts/review_status.py` sem bloqueante.
- [ ] PR da fonte mergeado; pasta atualizada com `git pull`.
- [ ] Plugin gerado com a versão nova; commit e tag enviados.
- [ ] Atualização conferida com o `doctor.py`.
- [ ] Time avisado, com o que mudou.

## O que não fazer
- Editar arquivos do plugin à mão.
- Criar tag antes do merge do PR: ela deve apontar para o commit da `main` com a release.
- Usar `git push --force` na `main` de qualquer repositório.
