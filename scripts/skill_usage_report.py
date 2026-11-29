#!/usr/bin/env python3
"""Relatório de uso das skills a partir do trace do guard. Por equipe, nunca por pessoa: o trace não tem identidade.

Uso: skill_usage_report.py --trace <arquivo.jsonl|pasta> [--skills .claude/skills] [--min-sessoes 20]
Métricas por skill: sessões em que foi carregada (pela ferramenta Skill ou pela leitura do SKILL.md), e a taxa
de sessões em que, depois de carregada, o verificador dela rodou. Taxa baixa indica skill carregada e não seguida."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness_traces import carregar, por_sessao, nome_base, skill_carregada, VERIFICADOR_SKILL

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trace", required=True)
    ap.add_argument("--skills", default=".claude/skills")
    ap.add_argument("--min-sessoes", type=int, default=20)
    a = ap.parse_args()
    eventos = carregar(a.trace)
    sessoes = por_sessao(eventos)
    conhecidas = sorted(p.name for p in Path(a.skills).iterdir() if p.is_dir()) if Path(a.skills).exists() else []
    st = defaultdict(lambda: {"sessoes": set(), "via_skill": 0, "via_md": 0, "com_verificador": set(), "com_bloqueio": set()})
    for sid, evs in sessoes.items():
        primeira = {}
        for i, e in enumerate(evs):
            if skill_carregada(e):
                n = nome_base(e.get("nome"))
                if not n: continue
                primeira.setdefault(n, i)
                st[n]["sessoes"].add(sid)
                st[n]["via_skill" if e.get("evento") == "skill" else "via_md"] += 1
        for n, i in primeira.items():
            for e in evs[i:]:
                if e.get("evento") == "verificador" and VERIFICADOR_SKILL.get(nome_base(e.get("nome"))) == n:
                    st[n]["com_verificador"].add(sid); break
            if any(e.get("evento") == "bloqueio" for e in evs[i:]): st[n]["com_bloqueio"].add(sid)
    total = len(sessoes)
    print(f"# Uso das skills — {total} sessões, {len(eventos)} eventos\n")
    if total < a.min_sessoes:
        print(f"> Amostra pequena ({total} sessões, mínimo {a.min_sessoes}): leia os números como indício, não como medida.\n")
    print("| skill | sessões | via Skill | via leitura | verificador após carga | com bloqueio |")
    print("|---|---|---|---|---|---|")
    for n in sorted(set(conhecidas) | set(st)):
        d = st.get(n)
        if not d or not d["sessoes"]:
            print(f"| {n} | 0 | 0 | 0 | - | - |"); continue
        taxa = 100.0 * len(d["com_verificador"]) / len(d["sessoes"])
        print(f"| {n} | {len(d['sessoes'])} | {d['via_skill']} | {d['via_md']} | {taxa:.0f}% | {len(d['com_bloqueio'])} |")
    nunca = [n for n in conhecidas if n not in st or not st[n]["sessoes"]]
    print(f"\nSkills sem nenhuma carga no período: {', '.join(nunca) if nunca else 'nenhuma'}")

if __name__ == "__main__":
    main()
