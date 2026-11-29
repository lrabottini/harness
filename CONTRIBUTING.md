# Como contribuir com o harness

A fonte do harness é este repositório. O plugin (`harness-plugin`) é **gerado** dela: nunca edite o plugin à mão.

## Regras
1. **Nada direto na `main`.** Branch, PR e revisão do dono (`.github/CODEOWNERS`).
2. **Todo teste passa antes do PR:** `python scripts/run-all-tests.py` (precisa de bash; no Windows, o Git Bash; no macOS, `brew install gnu-sed`).
3. **O harness vale em qualquer sistema.** Python puro; caminhos com `/`; saída em UTF-8; nada de `python3`, `py -3`, `cmd` ou `powershell` em skill ou script de runtime (o `skill_lint.py` e o `test-portabilidade.sh` conferem).
4. **Contribuição que muda comportamento tem teste.** Verificador novo ou regra nova: um caso que passa e um que reprova, na bateria da skill.
5. **Conteúdo técnico passa por revisão de quem entende** (`docs/reviews/README.md`): referência alterada fica "desatualizada" no registro de revisões até ser revisada de novo.

## Ambiente de desenvolvimento
    git clone https://github.com/lrabottini/harness && cd harness
    python scripts/instalar-hooks.py --escopo usuario     # o guard também protege quem mantém o harness
    python scripts/doctor.py
    python scripts/run-all-tests.py

## Fluxo de uma mudança
    git checkout -b feature/nome-da-mudanca
    # edite, rode: python scripts/run-all-tests.py
    git add -A && git commit -m "feat: descrição" && git push -u origin feature/nome-da-mudanca
Abra o PR. Depois do merge, gere e publique o plugin (`docs/manutencao-release.md`).

## Escrevendo ou alterando uma skill
- `SKILL.md` com até 500 linhas, passos numerados, tabela de **Recuperação de falhas** (sintoma, causa, ação concreta; "tente de novo" não vale), Fronteira, Não faz, Retroalimentação.
- A descrição (frontmatter) diz **quando usar**, em até 1024 caracteres (ideal: menos de 800).
- Detalhe vai para `references/`; passo repetitivo vai para script.
- `python scripts/skill_lint.py` e `python scripts/refs_check.py` sem bloqueante.
- Atrito que você encontrou ao usar o harness: registre com a skill `harness-feedback`.

## Reportar problema de segurança
Veja `SECURITY.md`. Não abra issue pública.
