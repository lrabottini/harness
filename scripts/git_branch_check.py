#!/usr/bin/env python3
"""Barra commit e push em branch protegido nos hooks do git (pre-commit e pre-push).
Vale para qualquer cliente (terminal, IDE, agente): o guard do Claude Code só atua dentro da sessão do agente.
Os nomes protegidos vêm da mesma regra do guard (scanner.protected_branches): a lista protected_branches
de harness.config.json mais o branch para o qual origin/HEAD aponta.

Uso (chamado pelos hooks gerados por instalar-git-hooks.py):
  git_branch_check.py pre-commit            barra o commit se o branch atual é protegido
  git_branch_check.py pre-push              lê da entrada padrão as referências que o git vai enviar e barra se alguma é protegida
Exit 0 = segue; exit 1 = bloqueia."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / ".claude" / "hooks"))
from scanner import protected_branches  # noqa: E402

REF_BRANCH = "refs/heads/"
PRE_COMMIT, PRE_PUSH = "pre-commit", "pre-push"


def current_branch(repo):
    r = subprocess.run(["git", "-C", str(repo), "branch", "--show-current"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip()


def pushed_branches(linhas):
    """Nomes de branch que o push atinge. Cada linha do pre-push: <ref local> <sha local> <ref remota> <sha remota>.
    Remoção de branch aparece como ref local '(delete)' e também conta."""
    nomes = []
    for linha in linhas:
        partes = linha.split()
        if len(partes) >= 3 and partes[2].startswith(REF_BRANCH):
            nomes.append(partes[2][len(REF_BRANCH):])
    return nomes


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in (PRE_COMMIT, PRE_PUSH):
        print(__doc__); sys.exit(2)
    repo = Path.cwd()
    prot = protected_branches(repo)
    if sys.argv[1] == PRE_COMMIT:
        br = current_branch(repo)
        if br in prot:
            print(f"Commit bloqueado: '{br}' é um branch protegido. Crie um branch de feature (git checkout -b feat/...) e abra PR.")
            sys.exit(1)
        return
    alvos = [n for n in pushed_branches(sys.stdin.read().splitlines()) if n in prot]
    if alvos:
        print(f"Push bloqueado: {', '.join(sorted(set(alvos)))} é um branch protegido. Envie o seu branch de feature e abra PR.")
        sys.exit(1)


if __name__ == "__main__":
    main()
