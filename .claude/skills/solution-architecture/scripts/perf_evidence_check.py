#!/usr/bin/env python3
"""Verifica a prova de performance PERF-xxx segundo references/performance-evidence.md.

Uso: perf_evidence_check.py docs/specs/<feature>/evidence/perf/PERF-001.md
Formato: pares 'chave: valor' e uma tabela de execuções com colunas execucao | p95_ms | p99_ms | erro_pct.
Código de saída 0 se válida, 1 se inválida."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import re, statistics, sys
from pathlib import Path

REQUIRED = ["id", "qas", "operacao", "ambiente", "commit", "carga_req_s", "duracao_min",
            "aquecimento_min", "repeticoes", "criterio_p95_ms"]

def parse(text):
    kv = {}
    for line in text.splitlines():
        m = re.match(r"^\s*-?\s*([a-z_0-9]+)\s*:\s*(.+?)\s*$", line)
        if m: kv[m.group(1)] = m.group(2)
    rows = []
    for line in text.splitlines():
        if not line.strip().startswith("|"): continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"\d+", cells[0]):
            try:
                rows.append({"exec": int(cells[0]), "p95": float(cells[1]), "p99": float(cells[2]), "erro": float(cells[3])})
            except (ValueError, IndexError):
                pass
    return kv, rows

def check(path):
    problems = []
    kv, rows = parse(Path(path).read_text(encoding="utf-8"))
    for k in REQUIRED:
        if not kv.get(k) or kv[k].startswith("<"):
            problems.append(f"campo obrigatório ausente: {k}")
    if problems:
        return problems
    try:
        reps = int(kv["repeticoes"]); aq = float(kv["aquecimento_min"]); dur = float(kv["duracao_min"])
        crit = float(kv["criterio_p95_ms"].replace("ms", "").strip())
    except ValueError:
        return ["repeticoes, aquecimento_min, duracao_min e criterio_p95_ms precisam ser numéricos"]
    if reps < 3: problems.append(f"repetições insuficientes: {reps} (mínimo 3)")
    if aq < 1: problems.append("aquecimento menor que 1 minuto")
    if dur < 10: problems.append("duração menor que 10 minutos por execução")
    if not re.search(r"[0-9a-f]{7,40}", kv["commit"]): problems.append("commit ou versão medida não identificada")
    if len(rows) < reps: problems.append(f"tabela tem {len(rows)} execuções, esperado {reps}")
    if rows:
        p95s = [r["p95"] for r in rows]
        mean = statistics.mean(p95s)
        cv = (statistics.pstdev(p95s) / mean) if mean else 0
        if cv > 0.10: problems.append(f"variação entre execuções alta (CV do p95 = {cv:.1%}, limite 10%)")
        if mean > crit: problems.append(f"média do p95 ({mean:.0f} ms) acima do critério ({crit:.0f} ms)")
        for r in rows:
            if r["erro"] > 1.0: problems.append(f"execução {r['exec']}: taxa de erro {r['erro']}% acima de 1%")
            if r["p99"] < r["p95"]: problems.append(f"execução {r['exec']}: p99 menor que p95 (dado inconsistente)")
    return problems

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    p = Path(sys.argv[1])
    if not p.exists():
        print(f"Evidência não encontrada: {p}"); sys.exit(1)
    probs = check(p)
    if probs:
        print(f"PERF inválido ({p.name}):"); [print("  -", x) for x in probs]; sys.exit(1)
    print(f"PERF válido ({p.name})")

if __name__ == "__main__":
    main()
