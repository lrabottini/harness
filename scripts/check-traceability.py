#!/usr/bin/env python3
"""Rastreabilidade da feature: falha o PR se faltar artefato ou se algum item da spec não tem cenário.
Itens verificados: RF, OP, MSG e RNF de 02-spec.md precisam aparecer em 04-test-scenarios.md.
Os detalhes de cobertura (positivo, negativo, erro, limite) são verificados por scenarios_check.py."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import re, sys
from pathlib import Path
REQ = ["01-requirements.md", "02-spec.md", "03-architecture.md", "04-test-scenarios.md", "05-security.md", "06-lgpd.md"]
bad = []
for d in sorted(Path("docs/specs").glob("*/")):
    if not d.is_dir() or d.name.startswith("_"): continue
    miss = [f for f in REQ if not (d / f).exists()]
    if miss:
        bad.append(f"{d.name}: faltam {', '.join(miss)}"); continue
    spec = (d / "02-spec.md").read_text(encoding="utf-8")
    cen = (d / "04-test-scenarios.md").read_text(encoding="utf-8")
    items = set(re.findall(r"\b(?:RF|OP|MSG|RNF)-\d+\b", spec))
    sem = sorted(i for i in items if not re.search(r"\b" + re.escape(i) + r"\b", cen))
    if sem: bad.append(f"{d.name}: itens da spec sem cenário: {', '.join(sem)}")
if bad:
    print("Rastreabilidade falhou:\n- " + "\n- ".join(bad)); sys.exit(1)
print("Rastreabilidade OK")
