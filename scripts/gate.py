#!/usr/bin/env python3
"""Quality gate único: local (pre-commit/agente) e CI usam o MESMO script.
   gate.py --quick   -> lint, typecheck, unit, secrets
   gate.py --all     -> tudo (build, integration, e2e, sast, deps_audit)
Os comandos vêm de .claude/harness.config.json > commands. Comando vazio = FALHA em --all
(não existe "pular" gate silenciosamente)."""
import json, subprocess, sys, time
from pathlib import Path

cfg = json.loads((Path(__file__).parent.parent / ".claude" / "harness.config.json").read_text())
cmds = cfg["commands"]
QUICK = ["secrets", "lint", "typecheck", "unit"]
ALL = ["secrets", "lint", "typecheck", "build", "unit", "integration", "e2e", "sast", "deps_audit"]
mode = "all" if "--all" in sys.argv else "quick"
steps = ALL if mode == "all" else QUICK
results, failed = [], False
for name in steps:
    c = (cmds.get(name) or "").strip().replace("{python}", cfg.get("python", "python3"))
    if not c:
        status = "NÃO CONFIGURADO" if mode == "all" else "pulado (não configurado)"
        if mode == "all": failed = True
        results.append((name, status, 0)); continue
    t0 = time.time()
    r = subprocess.run(c, shell=True)
    ok = r.returncode == 0
    failed |= not ok
    results.append((name, "OK" if ok else f"FALHOU (exit {r.returncode})", time.time() - t0))
print("\n== HARNESS GATE (%s) ==" % mode)
for n, s, d in results: print(f"{n:<12} {s:<28} {d:5.1f}s")
sys.exit(1 if failed else 0)
