#!/usr/bin/env python3
"""Avalia a TRAJETÓRIA do agente numa skill: carregou a skill, rodou o verificador, na ordem, sem ações proibidas.
Não avalia o texto da resposta. A trajetória vem do trace do guard (HARNESS_TRACE_FILE por execução).

Uso: skill_eval.py --suite evals/suites/spec-writing.json --runs evals/runs [--json]
     skill_eval.py --todas --runs evals/runs
Execuções: arquivos <id_do_caso>__<n>.jsonl em --runs (um por execução do prompt do caso).
Critério: taxa de aprovação >= min_taxa (padrão 0.7) com pelo menos min_execucoes. Taxa de 70% a 90% é normal em
agentes não determinísticos; 100% em muitas execuções pede revisão do caso (talvez ele não discrimine).
Saída 1 se algum caso, com execuções suficientes, ficar abaixo do mínimo."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness_traces import carregar, nome_base, skill_carregada

def casa(ev, esp):
    nome = nome_base(ev.get("nome"))
    if esp["evento"] == "skill_carregada":
        return skill_carregada(ev) and nome == esp["nome"]
    return ev.get("evento") == esp["evento"] and (not esp.get("nome") or nome == esp["nome"])

def desc(esp):
    return f"{esp['evento']}:{esp.get('nome', '*')}"

def avaliar_execucao(eventos, espera):
    i = 0
    for esp in espera.get("sequencia", []):
        while i < len(eventos) and not casa(eventos[i], esp): i += 1
        if i >= len(eventos): return False, f"faltou {desc(esp)} (na ordem)"
        i += 1
    for esp in espera.get("proibido", []):
        if any(casa(e, esp) for e in eventos): return False, f"evento proibido presente: {desc(esp)}"
    mb = espera.get("max_bloqueios")
    n = sum(1 for e in eventos if e.get("evento") == "bloqueio")
    if mb is not None and n > mb: return False, f"{n} bloqueio(s) do guard (máximo {mb})"
    return True, "ok"

def avaliar_suite(suite, runs_dir):
    min_taxa, min_exec = suite.get("min_taxa", 0.7), suite.get("min_execucoes", 3)
    res = []
    for caso in suite["casos"]:
        arqs = sorted(Path(runs_dir).glob(f"{caso['id']}__*.jsonl")) if Path(runs_dir).exists() else []
        ok, motivos = 0, []
        for f in arqs:
            passou, m = avaliar_execucao(carregar(f), caso["espera"])
            ok += passou
            if not passou: motivos.append(m)
        n = len(arqs); taxa = ok / n if n else None
        if n == 0: veredito = "sem execuções"
        elif n < min_exec: veredito = "poucas execuções"
        elif taxa < min_taxa: veredito = "ABAIXO DO MÍNIMO"
        elif taxa == 1.0 and n >= 5: veredito = "ok (100%: confira se o caso discrimina)"
        else: veredito = "ok"
        res.append({"caso": caso["id"], "execucoes": n, "aprovadas": ok, "taxa": taxa, "veredito": veredito, "motivos": sorted(set(motivos))[:3]})
    return res

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suite"); ap.add_argument("--todas", action="store_true")
    ap.add_argument("--suites-dir", default="evals/suites"); ap.add_argument("--runs", default="evals/runs")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    arqs = sorted(Path(a.suites_dir).glob("*.json")) if a.todas else [Path(a.suite)]
    saida, falhou = [], False
    for f in arqs:
        suite = json.loads(f.read_text(encoding="utf-8"))
        for r in avaliar_suite(suite, a.runs):
            r["skill"] = suite["skill"]; r["status_suite"] = suite.get("status", "?"); saida.append(r)
            if r["veredito"] == "ABAIXO DO MÍNIMO": falhou = True
    if a.json:
        print(json.dumps(saida, ensure_ascii=False, indent=1))
    else:
        print("| skill | caso | execuções | aprovadas | taxa | veredito |"); print("|---|---|---|---|---|---|")
        for r in saida:
            t = "-" if r["taxa"] is None else f"{100*r['taxa']:.0f}%"
            print(f"| {r['skill']} | {r['caso']} | {r['execucoes']} | {r['aprovadas']} | {t} | {r['veredito']} |")
            for m in r["motivos"]: print(f"|  |  |  |  |  | ↳ {m} |")
        print(f"\nSuites com status ‘hipotese’ ainda não foram calibradas com execuções reais.") if any(r["status_suite"] == "hipotese" for r in saida) else None
    sys.exit(1 if falhou else 0)

if __name__ == "__main__":
    main()
