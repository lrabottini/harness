# Manutenção e release do harness

Para quem mantém o harness (`lrabottini/harness`). Os comandos valem em Windows, macOS e Linux (barras `/` funcionam em todos).

## Regras
1. **Fonte única:** este repositório. O plugin (`lrabottini/harness-plugin`) é gerado dela; nunca edite o plugin à mão.
2. **Nada direto na `main`:** toda mudança entra por branch e PR. A `main` é protegida, sem force push.
3. **Versão semântica:** MAJOR para quebra de uso, MINOR para funcionalidade nova, PATCH para correção.
4. **Antes do PR:** `python scripts/run-all-tests.py` sem falha.
5. **Sem atalhos:** não desligue o guard, não edite o gate para passar, não reescreva o histórico publicado.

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
    git status
    git add -A && git commit -m "release: harness plugin 2.4.0"
    git tag -a v2.4.0 -m "harness plugin 2.4.0"
    git push origin main && git push origin v2.4.0

O gerador preserva o `.git` da pasta de saída e recusa `.mcp.json` e skill perdida. Antes do `git push`, confira com `git status` que só mudaram arquivos do plugin; se o push for recusado, pare e não force.

## Atualização em cada máquina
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
