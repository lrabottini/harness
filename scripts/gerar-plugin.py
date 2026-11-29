#!/usr/bin/env python3
"""Gera o plugin de distribuição a partir da fonte do harness (.claude/).

Fonte única: este repositório. O plugin é derivado; nunca se edita o plugin à mão.
Uso:
  python scripts/gerar-plugin.py --versao 2.1.5 --saida ../plugin-build [--marketplace harness-lrabottini]
O que sai na pasta de saída:
  .claude-plugin/marketplace.json
  plugins/harness/.claude-plugin/plugin.json
  plugins/harness/skills/        (cópia de .claude/skills, sem exemplos de teste)
  plugins/harness/agents/        (cópia de .claude/agents)
  plugins/harness/hooks/         (guard.py, scanner.py, guard.cmd, hooks.json)
  plugins/harness/defaults/harness.config.json
Não copia: CLAUDE.md, docs/, scripts/, templates/, .github/, settings.json. Esses vivem no projeto."""
import argparse, json, shutil, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GUARD_CMD = 'cmd /c "${CLAUDE_PLUGIN_ROOT}/hooks/guard.cmd"'

def copia(src, dst):
    if dst.exists(): shutil.rmtree(dst)
    # exclui: caches, a pasta examples/ e arquivos de teste (test-*.sh, test-*.py); nunca pastas de skill
    ignora = shutil.ignore_patterns("__pycache__", "*.pyc", "examples", "test-*.sh", "test-*.py")
    shutil.copytree(src, dst, ignore=ignora)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--versao", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--marketplace", default="harness-lrabottini")
    a = ap.parse_args()
    out = Path(a.saida).resolve()
    git_tmp = None
    if out.exists():
        # preserva o .git do repositório de publicação
        if (out / ".git").exists():
            git_tmp = out.parent / (out.name + ".git-tmp")
            if git_tmp.exists(): shutil.rmtree(git_tmp)
            shutil.move(str(out / ".git"), str(git_tmp))
        shutil.rmtree(out)
    plug = out / "plugins" / "harness"
    (out / ".claude-plugin").mkdir(parents=True)
    (plug / ".claude-plugin").mkdir(parents=True)
    (plug / "hooks").mkdir(parents=True)
    (plug / "defaults").mkdir(parents=True)

    copia(RAIZ / ".claude" / "skills", plug / "skills")
    copia(RAIZ / ".claude" / "agents", plug / "agents")
    for arq in ("guard.py", "scanner.py", "guard.cmd"):
        origem = RAIZ / ".claude" / "hooks" / arq
        if not origem.exists():
            sys.exit(f"ERRO: {origem} não existe. guard.cmd precisa ser criado na fonte.")
        shutil.copy2(origem, plug / "hooks" / arq)
    shutil.copy2(RAIZ / ".claude" / "harness.config.json", plug / "defaults" / "harness.config.json")

    hooks = {"hooks": {
        "UserPromptSubmit": [{"hooks": [{"type": "command", "command": GUARD_CMD}]}],
        "PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": GUARD_CMD}]}]}}
    (plug / "hooks" / "hooks.json").write_text(json.dumps(hooks, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (plug / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": "harness", "version": a.versao,
        "description": "Harness de desenvolvimento: 12 skills do ciclo, subagentes de revisão e guardrails determinísticos.",
        "author": {"name": "lrabottini"}}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (out / ".claude-plugin" / "marketplace.json").write_text(json.dumps({
        "name": a.marketplace, "owner": {"name": "lrabottini"},
        "plugins": [{"name": "harness", "source": "./plugins/harness", "version": a.versao,
                     "description": "Harness de desenvolvimento com guardrails e 12 skills do ciclo"}]},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (out / ".gitignore").write_text("__pycache__/\n*.pyc\n", encoding="utf-8")
    if git_tmp is not None:
        shutil.move(str(git_tmp), str(out / ".git"))
    n = sum(1 for p in out.rglob("*") if p.is_file())
    print(f"plugin {a.versao} gerado em {out} ({n} arquivos)")

if __name__ == "__main__":
    main()
