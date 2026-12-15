#!/usr/bin/env python3
"""Quality gate único: local (pre-commit/agente) e CI usam o MESMO script.
   gate.py --quick   -> lint, typecheck, unit, secrets
   gate.py --all     -> tudo (build, integration, e2e, sast, deps_audit)
Os comandos vêm de .claude/harness.config.json > commands. Comando vazio = FALHA em --all
(não existe "pular" gate silenciosamente).
Configuração própria de um repositório (por exemplo o do harness): --config <arquivo> ou HARNESS_GATE_CONFIG.
Passo que não se aplica ao projeto: "n/a: <justificativa>" no lugar do comando. Fica visível no resumo, exige
justificativa e não vale para secrets nem unit."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import json, os, re, subprocess, sys, time
from pathlib import Path


def _python(cfg):
    """Interpretador que executa o gate (o mesmo em qualquer SO), salvo configuração explícita em harness.config.json."""
    py = cfg.get("python") or "auto"
    if py == "auto": py = sys.executable
    return f'"{py}"' if " " in py and not py.startswith('"') else py


REPO = Path(__file__).parent.parent


def _config_file():
    """Configuração dos passos: --config <arquivo>, ou HARNESS_GATE_CONFIG, ou .claude/harness.config.json.
    Caminho relativo conta a partir da raiz do repositório. Variável vazia vale como ausente."""
    if "--config" in sys.argv:
        i = sys.argv.index("--config")
        if i + 1 >= len(sys.argv): print("ERRO: --config exige o caminho do arquivo."); sys.exit(2)
        escolhido = sys.argv[i + 1]
    else:
        escolhido = os.environ.get("HARNESS_GATE_CONFIG") or ""
    if not escolhido: return REPO / ".claude" / "harness.config.json"
    f = Path(escolhido)
    f = f if f.is_absolute() else REPO / f
    if not f.is_file(): print(f"ERRO: arquivo de configuração não encontrado: {f}"); sys.exit(2)
    return f


cfg = json.loads(_config_file().read_text(encoding="utf-8"))
cmds = cfg["commands"]
QUICK = ["secrets", "lint", "typecheck", "unit"]
ALL = ["secrets", "lint", "typecheck", "build", "unit", "integration", "e2e", "sast", "deps_audit"]
NA_RE = re.compile(r"^n/a\s*(?::\s*(.*))?$", re.IGNORECASE | re.DOTALL)  # "n/a: motivo" (também "N/A" e "n/a" sem motivo, que é reprovado)
NA_FORBIDDEN = ("secrets", "unit")  # passos que nunca podem ser dispensados
NA_MIN_REASON = 10  # caracteres mínimos da justificativa: "n/a: x" não conta
mode = "all" if "--all" in sys.argv else "quick"
steps = ALL if mode == "all" else QUICK
results, dispensed, failed = [], [], False
for name in steps:
    raw = (cmds.get(name) or "").strip()
    na = NA_RE.match(raw)
    if na:
        reason = (na.group(1) or "").strip()
        if name in NA_FORBIDDEN: status = "N/A NÃO PERMITIDO"
        elif len(reason) < NA_MIN_REASON: status = "N/A SEM JUSTIFICATIVA"
        else: status = "N/A"; dispensed.append((name, reason))
        failed |= status != "N/A"
        results.append((name, status, 0)); continue
    c = raw.replace("{python}", _python(cfg))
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
if dispensed:
    print("\nPassos dispensados (n/a) e justificativa:")
    for n, reason in dispensed: print(f"  {n}: {reason}")
sys.exit(1 if failed else 0)
