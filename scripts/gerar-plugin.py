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
  plugins/harness/hooks/         (guard.py, scanner.py; sem hooks.json)
  instalar-hooks.py, doctor.py, README.md   (na raiz)
  plugins/harness/defaults/harness.config.json
Não copia: CLAUDE.md, docs/, scripts/, templates/, .github/, settings.json. Esses vivem no projeto."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, shutil, sys
from pathlib import Path

# SemVer 2.0.0 (com pré-release e metadados opcionais): impede publicar um placeholder como "X.Y.Z" ou "latest"
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?(\+[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?$")

RAIZ = Path(__file__).resolve().parent.parent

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
    ap.add_argument("--repositorio", default="lrabottini/harness-plugin", help="dono/repositório do marketplace, usado na linha de instalação do README")
    a = ap.parse_args()
    if not SEMVER.match(a.versao):
        sys.exit(f"ERRO: --versao '{a.versao}' não é uma versão SemVer (exemplos: 2.4.0, 2.5.0-rc.1). Nada foi gerado.")
    # bloqueio: servidores de ferramenta (.mcp.json) não entram em skills nem em agentes do plugin
    proibidos = [f for base in (RAIZ / ".claude" / "skills", RAIZ / ".claude" / "agents") for f in base.rglob(".mcp.json")]
    if proibidos:
        sys.exit("ERRO: .mcp.json não é permitido em skills ou agentes do plugin (carrega todas as definições de ferramenta no contexto): "
                 + ", ".join(str(f.relative_to(RAIZ)) for f in proibidos))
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
    for arq in ("guard.py", "scanner.py"):
        origem = RAIZ / ".claude" / "hooks" / arq
        if not origem.exists():
            sys.exit(f"ERRO: {origem} não existe.")
        shutil.copy2(origem, plug / "hooks" / arq)
    shutil.copy2(RAIZ / ".claude" / "harness.config.json", plug / "defaults" / "harness.config.json")

    # Sem hooks.json: o registro do guard é feito por instalar-hooks.py, que resolve o interpretador de cada máquina
    # (forma exec, igual em qualquer SO). Os instaladores ficam na raiz do repositório do plugin.
    for arq in ("instalar-hooks.py", "doctor.py"):
        shutil.copy2(RAIZ / "scripts" / arq, out / arq)
    (out / "README.md").write_text("""# Harness (plugin do Claude Code)

Skills e subagentes do harness.

Instalação do plugin (Claude Code 2.1.275 ou superior):

    /plugin install harness --marketplace {repo}

Para o guard (hooks), registre uma vez por máquina, em qualquer sistema operacional:

    python instalar-hooks.py --escopo usuario
    python doctor.py

O instalador usa o Python que o executa, registra o guard em forma exec (sem shell) com onFailure=block e o copia para
~/.claude/harness/ (caminho estável). Exige Claude Code 2.1.295 ou superior. Veja docs/instalacao.md no repositório da fonte.
""".replace("{repo}", a.repositorio), encoding="utf-8")

    (plug / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": "harness", "version": a.versao,
        "description": f"Harness de desenvolvimento: {len(list((RAIZ / '.claude' / 'skills').iterdir()))} skills (ciclo completo e feedback), subagentes de revisão e guardrails determinísticos.",
        "author": {"name": "lrabottini"}}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (out / ".claude-plugin" / "marketplace.json").write_text(json.dumps({
        "name": a.marketplace, "owner": {"name": "lrabottini"},
        "description": "Marketplace do harness de desenvolvimento: skills, subagentes de revisão e guardrails para o Claude Code.",
        "plugins": [{"name": "harness", "source": "./plugins/harness", "version": a.versao,
                     "description": f"Harness de desenvolvimento com guardrails e {len(list((RAIZ / '.claude' / 'skills').iterdir()))} skills"}]},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (out / ".gitignore").write_text("__pycache__/\n*.pyc\n", encoding="utf-8")
    # integridade: toda skill da fonte precisa estar no plugin (evita perder skill por padrão de exclusão)
    fonte = sorted(d.name for d in (RAIZ / ".claude" / "skills").iterdir() if d.is_dir())
    gerado = sorted(d.name for d in (plug / "skills").iterdir() if d.is_dir())
    if fonte != gerado:
        sys.exit(f"ERRO: skills ausentes no plugin gerado: {sorted(set(fonte) - set(gerado))}")
    for d in fonte:
        if not (plug / "skills" / d / "SKILL.md").exists():
            sys.exit(f"ERRO: {d}/SKILL.md ausente no plugin gerado")
    if git_tmp is not None:
        shutil.move(str(git_tmp), str(out / ".git"))
    n = sum(1 for p in out.rglob("*") if p.is_file())
    print(f"plugin {a.versao} gerado em {out} ({n} arquivos)")

if __name__ == "__main__":
    main()
