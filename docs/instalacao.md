# Instalação (Windows, macOS e Linux)

O harness é Python puro. Nada nele depende de sistema operacional: os hooks usam a forma exec do Claude Code (sem shell), os scripts forçam UTF-8, os caminhos são tratados do mesmo jeito em qualquer sistema, e um único comando verifica tudo.

## Pré-requisitos
| Item | Para quê | Como conferir |
|---|---|---|
| Python 3.9 ou superior | Guard, verificadores, instaladores | Windows: `py -3 --version` ou `python --version` · macOS e Linux: `python3 --version` |
| Git | Commits, PRs, gate | `git --version` |
| Claude Code 2.1.295 ou superior | `onFailure` (o guard que não inicia bloqueia a ação) | `claude --version` |
| bash | **Só para rodar as baterias de teste do harness** (no Windows, o Git Bash) | `bash --version` |

No Windows, instale o Python pelo python.org (marque *Add python.exe to PATH*) ou pela Microsoft Store. Nos dois casos o `python` existe; `python3` pode não existir, e o harness não depende dele.

## Caminho A: harness no projeto
Na pasta do harness (clone de `lrabottini/harness`), uma vez por projeto:

    python scripts/instalar-harness.py --destino /caminho/do/projeto
    python scripts/doctor.py --projeto /caminho/do/projeto

(No Windows pode usar `C:/caminho/do/projeto`; barras `/` funcionam.) O instalador copia agentes, skills, guard, guardrails, modelos e scripts de uso; **nunca sobrescreve** o que o projeto já tem e difere (lista como "mantido"); mescla permissões; e registra o guard em `.claude/settings.local.json`, que é por máquina e fica fora do git. Cada pessoa que clonar o projeto roda `python scripts/instalar-hooks.py --escopo projeto-local` uma vez.

## Caminho B: plugin (todos os projetos de uma pessoa)
1. Dentro do Claude Code: `/plugin marketplace add lrabottini/harness-plugin`
2. No terminal: `claude plugin install harness@harness-lrabottini --scope user`
3. Registre o guard (o plugin traz skills e agentes; o guard é registrado por máquina, porque o interpretador muda por sistema):

       git clone https://github.com/lrabottini/harness-plugin
       python harness-plugin/instalar-hooks.py --escopo usuario
       python harness-plugin/doctor.py

O instalador copia o guard para `~/.claude/harness/` (caminho estável: o cache do plugin muda a cada versão) e registra os hooks em `~/.claude/settings.json`.

## Atualizar
    claude plugin update harness@harness-lrabottini
    python harness-plugin/instalar-hooks.py --escopo usuario      # atualiza o guard copiado
Depois, `/reload-plugins` numa sessão aberta. O `doctor.py` avisa quando o guard instalado difere da fonte.

## Hooks do git (segunda camada, vale para commits feitos sem o agente)
    python scripts/instalar-git-hooks.py
O `pre-commit` barra o commit direto num branch protegido, e o `pre-push` barra o envio de qualquer referência que aponte para um branch protegido (inclusive remoção e `--all`). Os nomes protegidos são os de `protected_branches` em `harness.config.json` mais o branch para o qual `origin/HEAD` aponta, a mesma regra do guard (`scanner.protected_branches`). Depois a verificação de segredo e o gate rodam como antes. O hook roda no terminal, na IDE e no agente, mas quem usa `--no-verify` o ignora: isso só fecha no servidor, com a proteção de branch do GitHub.
Quem já tinha os hooks instalados precisa rodar o instalador de novo para receber a checagem de branch.

## Como o hook é registrado (e por quê)
Cada handler é `command` = caminho absoluto do Python que rodou o instalador, `args` = caminho do guard, `timeout` = 10, `onFailure` = `block`. Isso evita todos os problemas de forma shell: `python3` contra `python`, `cmd` contra `sh`, aspas e barras invertidas (o Claude Code entrega `${CLAUDE_PLUGIN_ROOT}` com `\` no Windows, que o Git Bash interpreta como escape). Em exec não há shell algum.

## Problemas comuns
| Sintoma | Causa provável | Ação |
|---|---|---|
| `doctor` diz "Guard ativo: FALHA" | Hooks não registrados | `python scripts/instalar-hooks.py --escopo usuario` |
| `doctor` mostra "forma antiga (shell)" | Hook de versão anterior, dependente de SO | Rode o instalador: ele substitui a forma antiga |
| Instalador recusa por versão | Claude Code anterior a 2.1.295 | Atualize o Claude Code |
| Todas as ações bloqueadas depois de mover ou desinstalar o Python | `onFailure=block` age: o guard não inicia | Reinstale o Python ou rode `instalar-hooks.py` com o novo interpretador |
| Baterias de teste pedem bash | Windows sem Git Bash | Instale o Git for Windows |
| Baterias de teste pedem GNU sed | macOS usa o sed do BSD | `brew install gnu-sed` |

## Desinstalar
    python scripts/instalar-hooks.py --escopo usuario --remover
    python scripts/instalar-git-hooks.py --remover
