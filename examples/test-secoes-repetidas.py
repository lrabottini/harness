#!/usr/bin/env python3
"""Regressão (ACAO de leitura de seção repetida): cada verificador deve enxergar TODAS as ocorrências de um título."""
import importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = "## Escopo\nDentro: CASO-A\n\n## Outra coisa\nx\n\n## Escopo\nFora: CASO-B\n"

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str((ROOT / path).parent))
    spec.loader.exec_module(mod)
    return mod

falhas = []
def conf(nome, texto, esperado=("CASO-A", "CASO-B")):
    for e in esperado:
        if e not in texto: falhas.append(f"{nome}: perdeu {e}")
    if not falhas or not any(nome in f for f in falhas): print(f"OK    {nome} lê todas as ocorrências")

gc = load(".claude/skills/requirements-analysis/scripts/gap_check.py", "gc")
conf("gap_check", gc.get_sec(gc.split_sections(MD), "Escopo"))
schema = json.loads((ROOT / ".claude/skills/spec-writing/schema/spec-deliverable.json").read_text(encoding="utf-8"))
sc = load(".claude/skills/spec-writing/scripts/spec_check.py", "sc")
conf("spec_check", sc.section_map(MD, schema).get("escopo", ""))
tc = load(".claude/skills/test-scenarios/scripts/scenarios_check.py", "tc")
conf("scenarios_check", tc.section(MD, ["escopo"]))
ch = load(".claude/skills/solution-architecture/scripts/check_handoff.py", "ch")
conf("check_handoff", ch.section(MD, "Escopo"))
sg = load(".claude/skills/security-testing/scripts/sec_catalog.py", "sg")
conf("sec_catalog", sg.section(MD, ["escopo"]))
pc = load(".claude/skills/lgpd-privacy-review/scripts/privacy_check.py", "pc")
conf("privacy_check", pc.section(MD, ["escopo"]))
if falhas:
    print("FALHA " + "; ".join(falhas)); sys.exit(1)
print("Todos os casos passaram.")
