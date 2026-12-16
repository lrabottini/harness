#!/usr/bin/env python3
"""Instala os hooks do git (pre-commit e pre-push) do harness: segunda camada, vale também para commits feitos sem o agente.
Python puro, igual em Windows, macOS e Linux. O interpretador é o que roda este instalador, em caminho absoluto.
O git roda hooks com o sh dele (no Windows, o do Git for Windows), então o script gerado é um sh simples.

Uso: instalar-git-hooks.py [--repo DIR] [--remover]"""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, stat, subprocess, sys
from pathlib import Path

MARCA = "# gerado por scripts/instalar-git-hooks.py"

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="."); ap.add_argument("--remover", action="store_true")
    a = ap.parse_args()
    r = subprocess.run(["git", "-C", a.repo, "rev-parse", "--git-path", "hooks"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    top = subprocess.run(["git", "-C", a.repo, "rev-parse", "--show-toplevel"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or top.returncode: print("ERRO: não é um repositório git."); sys.exit(2)
    pasta = Path(a.repo) / r.stdout.strip() if not Path(r.stdout.strip()).is_absolute() else Path(r.stdout.strip())
    py = Path(sys.executable).as_posix()
    # a checagem de branch vem primeiro: no pre-push ela lê da entrada padrão as referências que o git vai enviar
    hooks = {"pre-commit": f'#!/bin/sh\n{MARCA}\n"{py}" scripts/git_branch_check.py pre-commit || exit 1\n"{py}" .claude/hooks/scanner.py --staged || {{ echo "Commit bloqueado: PII/segredo."; exit 1; }}\n"{py}" scripts/gate.py --quick\n',
             "pre-push": f'#!/bin/sh\n{MARCA}\n"{py}" scripts/git_branch_check.py pre-push || exit 1\n"{py}" scripts/gate.py --all\n'}
    pasta.mkdir(parents=True, exist_ok=True)
    for nome, conteudo in hooks.items():
        alvo = pasta / nome
        if a.remover:
            if alvo.exists() and MARCA in alvo.read_text(encoding="utf-8", errors="ignore"): alvo.unlink(); print(f"removido {nome}")
            continue
        if alvo.exists() and MARCA not in alvo.read_text(encoding="utf-8", errors="ignore"):
            print(f"AVISO: {nome} existente e que não é do harness foi mantido. Integre à mão."); continue
        alvo.write_text(conteudo, encoding="utf-8", newline="\n"); alvo.chmod(alvo.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        print(f"instalado {nome}")

if __name__ == "__main__":
    main()
