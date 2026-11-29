# Manutenção e release do harness

Este documento é para quem mantém o harness (repositório `lrabottini/harness`). Não é copiado para os projetos.

## Regras
1. **Fonte única:** `lrabottini/harness`. O plugin (`lrabottini/harness-plugin`) é gerado a partir dela. Nunca edite o plugin à mão.
2. **Nada direto na `main`:** toda mudança entra por branch e pull request. A `main` é protegida, sem force push.
3. **Versão:** semântica. MAJOR para quebra de uso, MINOR para funcionalidade nova, PATCH para correção.
4. **Baterias antes do PR:** todos os `examples/test-*.sh` e `scripts/refs_check.py` precisam passar.
5. **Sem atalhos:** não desligue o guard, não edite o gate para passar, não reescreva o histórico publicado.

## Mudança na fonte (cada alteração)
Na pasta `harness`, com o Claude Code local ou o terminal:

```powershell
cd C:\Users\luciano.rabottini\projetos\harness
git checkout main
git pull origin main
git checkout -b feature/nome-da-mudanca
# edite e rode as baterias
git add -A
git commit -m "feat: descrição"
git push -u origin feature/nome-da-mudanca
```

Abra o PR no GitHub e faça o merge depois da revisão.

## Publicação do plugin (cada release)
Depois do merge, na `main` atualizada:

```powershell
cd C:\Users\luciano.rabottini\projetos\harness
git checkout main
git pull origin main
py -3 scripts\gerar-plugin.py --versao X.Y.Z --saida ..\harness-plugin
cd ..\harness-plugin
git status
git add -A
git commit -m "release: harness plugin X.Y.Z"
git tag -a vX.Y.Z -m "harness plugin X.Y.Z"
git push origin main
git push origin vX.Y.Z
```

Antes do `git push`, confira com `git status` que só mudaram arquivos do plugin. Se o push for recusado, pare e não force.

## Atualização no Claude Code (cada máquina)
Na CLI:

```
/plugin marketplace update harness-lrabottini
/plugin update harness@harness-lrabottini
/reload-plugins
```

Confirme com `/hooks`. Se os comandos `update` não existirem na versão instalada, use o menu `/plugin`.

## Checklist de release
- [ ] Baterias da fonte passam.
- [ ] PR da fonte com merge feito.
- [ ] Pasta `harness` atualizada com `git pull`.
- [ ] Plugin gerado com a versão nova.
- [ ] Commit e tag enviados no `harness-plugin`.
- [ ] Atualização no Claude Code conferida.
- [ ] Time avisado, com o que mudou.

## O que não fazer
- Editar arquivos em `harness-plugin` ou em `..\harness-plugin` à mão.
- Criar tag antes do merge do PR. A tag deve apontar para o commit da `main` que contém a release.
- Usar `git push --force` na `main` de qualquer um dos repositórios.
- Gerar o plugin de uma pasta que não esteja na `main` atualizada.
