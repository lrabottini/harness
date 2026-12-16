#!/usr/bin/env python3
"""Instala o harness num projeto (modo projeto). Python puro, igual em Windows, macOS e Linux.

Copia agentes, skills (sem exemplos nem testes), o guard, guardrails, modelos e scripts de uso; mescla permissões em
.claude/settings.json; ajusta o .gitignore; e registra o guard como hook LOCAL da máquina (settings.local.json).
Nunca sobrescreve o que o projeto já tem e difere do harness (lista como 'mantido'); --forcar sobrescreve com .bak.

Uso: instalar-harness.py --destino DIR [--fonte DIR] [--forcar] [--sem-hooks] [--simular] [--sem-on-failure] [--versao-claude X.Y.Z]"""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, filecmp, json, shutil, subprocess, sys
from pathlib import Path

SELF = Path(__file__).resolve()
SCRIPTS_DE_USO = ["gate.py", "check-traceability.py", "retro_check.py", "retro_report.py", "skill_usage_report.py", "skill_eval.py",
                  "harness_traces.py", "instalar-hooks.py", "doctor.py", "instalar-git-hooks.py", "git_branch_check.py"]
IGNORAR = shutil.ignore_patterns("__pycache__", "*.pyc", "examples", "test-*.sh", "test-*.py")
GITIGNORE = [".claude/settings.local.json", "evals/runs/*.jsonl", "__pycache__/", "*.pyc"]

class Contagem:
    def __init__(self): self.novo = self.igual = self.mantido = self.forcado = 0; self.itens = []
    def reg(self, tipo, caminho): setattr(self, tipo, getattr(self, tipo) + 1); self.itens.append((tipo, caminho))

def copiar_arquivo(src, dst, c, forcar, simular, raiz):
    rel = dst.relative_to(raiz).as_posix()
    if not dst.exists():
        c.reg("novo", rel)
        if not simular: dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
    elif filecmp.cmp(src, dst, shallow=False): c.reg("igual", rel)
    elif forcar:
        c.reg("forcado", rel)
        if not simular: shutil.copy2(dst, dst.with_name(dst.name + ".bak")); shutil.copy2(src, dst)
    else: c.reg("mantido", rel)

def copiar_arvore(src, dst, c, forcar, simular, raiz, ignorar=None):
    ign = ignorar or (lambda d, n: [])
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(src)
        if p.is_dir(): continue
        if any(part in ("__pycache__", "examples") for part in rel.parts) or p.suffix == ".pyc" or (p.name.startswith("test-") and p.suffix in (".sh", ".py")): continue
        copiar_arquivo(p, dst / rel, c, forcar, simular, raiz)

def mesclar_settings(src, dst, c, simular, raiz):
    rel = dst.relative_to(raiz).as_posix()
    novo = json.loads(src.read_text(encoding="utf-8"))
    if not dst.exists():
        c.reg("novo", rel)
        if not simular: dst.parent.mkdir(parents=True, exist_ok=True); dst.write_text(json.dumps(novo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    try: atual = json.loads(dst.read_text(encoding="utf-8") or "{}")
    except Exception: print(f"ERRO: {rel} não é JSON válido; corrija antes de instalar."); sys.exit(2)
    perm_a, perm_n = atual.setdefault("permissions", {}), novo.get("permissions", {})
    mudou = False
    for k, v in perm_n.items():
        if isinstance(v, list):
            lista = perm_a.setdefault(k, [])
            for x in v:
                if x not in lista: lista.append(x); mudou = True
    c.reg("novo" if mudou else "igual", rel + " (permissões mescladas)")
    if mudou and not simular:
        shutil.copy2(dst, dst.with_name(dst.name + ".bak")); dst.write_text(json.dumps(atual, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--destino", required=True); ap.add_argument("--fonte")
    ap.add_argument("--forcar", action="store_true"); ap.add_argument("--sem-hooks", action="store_true"); ap.add_argument("--simular", action="store_true")
    ap.add_argument("--sem-on-failure", action="store_true"); ap.add_argument("--versao-claude")
    a = ap.parse_args()
    fonte = Path(a.fonte).resolve() if a.fonte else SELF.parent.parent
    if not (fonte / ".claude" / "skills").exists(): print(f"ERRO: {fonte} não parece o repositório do harness (sem .claude/skills). Use --fonte."); sys.exit(2)
    dest = Path(a.destino).resolve()
    if not dest.is_dir(): print(f"ERRO: destino {dest} não existe."); sys.exit(2)
    if dest == fonte: print("ERRO: destino e fonte são a mesma pasta."); sys.exit(2)
    c = Contagem(); s, f = a.simular, a.forcar
    copiar_arvore(fonte / ".claude" / "agents", dest / ".claude" / "agents", c, f, s, dest)
    copiar_arvore(fonte / ".claude" / "skills", dest / ".claude" / "skills", c, f, s, dest)
    for nome in ("guard.py", "scanner.py"): copiar_arquivo(fonte / ".claude" / "hooks" / nome, dest / ".claude" / "hooks" / nome, c, f, s, dest)
    copiar_arquivo(fonte / ".claude" / "harness.config.json", dest / ".claude" / "harness.config.json", c, False, s, dest)
    mesclar_settings(fonte / ".claude" / "settings.json", dest / ".claude" / "settings.json", c, s, dest)
    claude_md = dest / "CLAUDE.md"
    if claude_md.exists() and not filecmp.cmp(fonte / "CLAUDE.md", claude_md, shallow=False):
        copiar_arquivo(fonte / "CLAUDE.md", dest / "CLAUDE.harness.md", c, f, s, dest); print("CLAUDE.md do projeto mantido; as regras do harness estão em CLAUDE.harness.md. Una os dois à mão.")
    else: copiar_arquivo(fonte / "CLAUDE.md", claude_md, c, f, s, dest)
    copiar_arvore(fonte / "docs" / "guardrails", dest / "docs" / "guardrails", c, f, s, dest)
    copiar_arvore(fonte / "templates", dest / "templates", c, f, s, dest)
    copiar_arvore(fonte / "evals" / "suites", dest / "evals" / "suites", c, f, s, dest)
    for nome in SCRIPTS_DE_USO:
        if (fonte / "scripts" / nome).exists(): copiar_arquivo(fonte / "scripts" / nome, dest / "scripts" / nome, c, f, s, dest)
    gi = dest / ".gitignore"; texto = gi.read_text(encoding="utf-8") if gi.exists() else ""
    faltam = [l for l in GITIGNORE if l not in texto.splitlines()]
    if faltam:
        c.reg("novo", ".gitignore (+" + str(len(faltam)) + " linhas)")
        if not s: gi.write_text(texto + ("" if not texto or texto.endswith("\n") else "\n") + "\n".join(faltam) + "\n", encoding="utf-8")
    else: c.reg("igual", ".gitignore")
    for tipo, caminho in c.itens:
        if tipo in ("novo", "forcado", "mantido"): print(f"{tipo:8} {caminho}")
    print(f"\n{c.novo} novos · {c.igual} iguais · {c.mantido} mantidos (diferem do harness) · {c.forcado} sobrescritos" + (" · SIMULAÇÃO, nada foi gravado" if s else ""))
    if c.mantido and not f: print("Para sobrescrever os mantidos (com .bak): repita com --forcar.")
    if not a.sem_hooks and not s:
        cmd = [sys.executable, str(SELF.parent / "instalar-hooks.py"), "--escopo", "projeto-local", "--projeto", str(dest)]
        if a.sem_on_failure: cmd.append("--sem-on-failure")
        if a.versao_claude: cmd += ["--versao-claude", a.versao_claude]
        r = subprocess.run(cmd)
        if r.returncode: print("O harness foi copiado, mas o registro dos hooks falhou (veja acima). Corrija e rode scripts/instalar-hooks.py."); sys.exit(r.returncode)
    print("\nPróximo passo: python scripts/doctor.py   (confere o ambiente e os hooks)")

if __name__ == "__main__":
    main()
