#!/usr/bin/env python3
"""Reexecuta um comando N vezes para reproduzir testes instáveis e medir estabilidade.

Uso:
  repeat_runs.py --cmd "python -m pytest -q --junitxml={junit}" --runs 5 --seed 1234 \
                 --junit-pattern "evidence/runs/run-{i}.xml" --out evidence/estabilidade.md

  {i} no --junit-pattern é trocado pelo número da execução (1..N).
  --cmd pode conter {junit} (caminho do XML desta execução) e {seed} (seed registrada).
  A seed é exportada como TEST_SEED e como argumento {seed}, para repetir a mesma ordem.
Saída: estabilidade.md com a tabela por teste e taxa_verde_primeira (% de execuções completas sem falha)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, os, subprocess, sys, xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date
from pathlib import Path

def read_junit(path):
    """Retorna {nome_do_teste: 'pass'|'fail'|'skip'} de um arquivo JUnit XML."""
    out = {}
    if not Path(path).exists():
        return None
    root = ET.parse(path).getroot()
    for tc in root.iter("testcase"):
        name = f"{tc.get('classname', '')}::{tc.get('name', '')}".strip(":")
        if tc.find("failure") is not None or tc.find("error") is not None:
            out[name] = "fail"
        elif tc.find("skipped") is not None:
            out[name] = "skip"
        else:
            out[name] = "pass"
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cmd", required=True)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--seed", default="0")
    ap.add_argument("--junit-pattern", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.runs < 2:
        print("Use pelo menos 2 execuções para medir instabilidade."); sys.exit(2)
    env = dict(os.environ, TEST_SEED=a.seed)
    exits, per_test = [], defaultdict(lambda: {"exec": 0, "fail": 0})
    for i in range(1, a.runs + 1):
        junit = a.junit_pattern.replace("{i}", str(i))
        Path(junit).parent.mkdir(parents=True, exist_ok=True)
        cmd = a.cmd.replace("{junit}", junit).replace("{seed}", a.seed)
        r = subprocess.run(cmd, shell=True, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        res = read_junit(junit)
        if res is None:
            print(f"Execução {i}: XML não gerado em {junit}. Verifique o comando.", file=sys.stderr)
            res = {}
        falhou_xml = any(v == "fail" for v in res.values())
        # verde = código de saída 0 E nenhum teste falho no XML (o código sozinho pode mentir)
        exits.append(0 if (r.returncode == 0 and not falhou_xml) else (r.returncode or 1))
        for name, outcome in res.items():
            per_test[name]["exec"] += 1
            if outcome == "fail": per_test[name]["fail"] += 1
    verdes = sum(1 for e in exits if e == 0)
    taxa = 100.0 * verdes / a.runs
    flaky = [n for n, v in per_test.items() if 0 < v["fail"] < v["exec"]]
    always = [n for n, v in per_test.items() if v["fail"] == v["exec"] and v["exec"] > 0]
    lines = [f"# Estabilidade — {date.today().isoformat()}", "",
             f"- comando: `{a.cmd}`",
             f"- execuções: {a.runs}",
             f"- seed: {a.seed}",
             f"- códigos de saída: {', '.join(str(e) for e in exits)}",
             f"- taxa_verde_primeira: {taxa:.1f}",
             f"- testes_instaveis: {len(flaky)}",
             f"- testes_sempre_falhando: {len(always)}", "",
             "| teste | execuções | falhas | estado |", "|---|---|---|---|"]
    for name in sorted(per_test):
        v = per_test[name]
        if v["fail"] == 0: estado = "estável"
        elif v["fail"] == v["exec"]: estado = "falha sempre (regra ou setup)"
        else: estado = "instável: quarentena com ticket e prazo ou correção"
        lines.append(f"| {name} | {v['exec']} | {v['fail']} | {estado} |")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Estabilidade gravada em {a.out}: taxa_verde_primeira={taxa:.1f}, instáveis={len(flaky)}")

if __name__ == "__main__":
    main()
