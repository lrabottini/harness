#!/usr/bin/env python3
"""Critério mínimo de profundidade das referências de cada skill.

Condições (todas obrigatórias):
  1. pelo menos MIN_REFS arquivos em references/
  2. cada referência tem pelo menos MIN_CHARS caracteres e pelo menos um título
  3. cada referência é citada no SKILL.md (sem referência órfã)
  4. cada caminho references/*.md citado no SKILL.md existe (sem link quebrado)
Uso: refs_check.py [--root .] [--min-refs 10] [--min-chars 600] [--skill NOME]
Código de saída 1 se alguma skill não atende ao critério."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, re, sys
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--min-refs", type=int, default=10)
    ap.add_argument("--min-chars", type=int, default=600)
    ap.add_argument("--skill")
    a = ap.parse_args()
    politica = {}
    try:
        import json as _j
        politica = _j.loads((Path(a.root) / "scripts" / "refs-policy.json").read_text(encoding="utf-8")).get("min_refs", {})
    except Exception:
        pass
    base = Path(a.root) / ".claude" / "skills"
    skills = [base / a.skill] if a.skill else sorted(p for p in base.iterdir() if p.is_dir())
    falhas = 0
    for s in skills:
        problemas = []
        refs_dir = s / "references"
        arquivos = sorted(refs_dir.glob("*.md")) if refs_dir.exists() else []
        minimo = politica.get(s.name, a.min_refs)
        if len(arquivos) < minimo:
            problemas.append(f"{len(arquivos)} referências (mínimo {minimo})")
        sk = (s / "SKILL.md").read_text(encoding="utf-8", errors="ignore") if (s / "SKILL.md").exists() else ""
        for f in arquivos:
            t = f.read_text(encoding="utf-8", errors="ignore")
            if len(t) < a.min_chars: problemas.append(f"{f.name} com {len(t)} caracteres (mínimo {a.min_chars})")
            if not re.search(r"(?m)^#\s", t): problemas.append(f"{f.name} sem título")
            if f.name not in sk: problemas.append(f"{f.name} não é citada no SKILL.md (órfã)")
        for ref in set(re.findall(r"(?<![\w./-])references/([\w.-]+\.md)", sk)):  # só caminhos locais; ../outra/references/ é cross-skill
            if not (refs_dir / ref).exists(): problemas.append(f"link quebrado: references/{ref}")
        status = "OK" if not problemas else "NÃO ATENDE"
        print(f"{s.name:<24} {len(arquivos):>3} referências  {status}")
        for p in problemas[:12]: print(f"    - {p}")
        if len(problemas) > 12: print(f"    … e mais {len(problemas)-12}")
        if problemas: falhas += 1
    print(f"\n{len(skills)-falhas} de {len(skills)} skills atendem ao critério.")
    sys.exit(1 if falhas else 0)

if __name__ == "__main__":
    main()
