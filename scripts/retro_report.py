#!/usr/bin/env python3
"""Relatório mensal de retroalimentação: onde as falhas nascem, o que está parado e qual skill revisar.

Uso: retro_report.py --root . [--today AAAA-MM-DD]"""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from retro_check import kv, PHASES

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    ap.add_argument("--today")
    a = ap.parse_args()
    root = Path(a.root)
    fals = {p.stem: kv(p) for p in sorted((root / "docs" / "retro" / "falhas").glob("FAL-*.md"))}
    acoes = {p.stem: kv(p) for p in sorted((root / "docs" / "retro" / "acoes").glob("ACAO-*.md"))}
    print(f"# Retroalimentação — {len(fals)} falhas, {len(acoes)} ações\n")
    print("## Falhas por fase de origem (onde deveriam ter sido pegas)")
    origem = Counter(f.get("origem", "?") for f in fals.values())
    for fase in PHASES:
        if origem.get(fase): print(f"- {fase}: {origem[fase]}")
    print("\n## Falhas por tipo")
    for t, n in Counter(f.get("tipo", "?") for f in fals.values()).most_common():
        print(f"- {t}: {n}")
    print("\n## Escapes (detectadas em fase posterior à origem)")
    esc = [fid for fid, f in fals.items() if f.get("origem") in PHASES and f.get("detectada") in PHASES and PHASES.index(f["detectada"]) > PHASES.index(f["origem"])]
    print(", ".join(esc) if esc else "nenhum")
    print("\n## Recorrências (mesma origem e tipo)")
    grp = defaultdict(list)
    for fid, f in fals.items(): grp[(f.get("origem"), f.get("tipo"))].append(fid)
    rec = [(k, v) for k, v in grp.items() if len(v) >= 2]
    for (o, t), ids in rec: print(f"- {o} / {t}: {', '.join(ids)}")
    if not rec: print("nenhuma")
    print("\n## Ações abertas por skill alvo (quem precisa revisar)")
    abertas = Counter(a.get("skill_alvo", "?") for a in acoes.values() if a.get("status") in ("aberta", "em revisao"))
    for skill, n in abertas.most_common(): print(f"- {skill}: {n}")
    if not abertas: print("nenhuma")
    print("\n## Ações implementadas")
    impl = [aid for aid, a in acoes.items() if a.get("status") == "implementada"]
    print(", ".join(impl) if impl else "nenhuma")

if __name__ == "__main__":
    main()
