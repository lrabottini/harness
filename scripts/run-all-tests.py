#!/usr/bin/env python3
"""Roda todas as baterias do harness com um comando, em Windows, macOS e Linux.

As baterias são scripts bash (Git Bash no Windows). O executor cria 'shims' para o que muda por sistema, sem tocar na
sua máquina: 'python3' (que não existe numa instalação comum do Windows) aponta para o Python que roda este executor, e no
macOS o 'sed' aponta para o GNU sed (brew install gnu-sed), porque as baterias usam 'sed -i' do GNU.

Uso: run-all-tests.py [--filtro TEXTO] [--listar] [--falha-rapida] [--forcar-shim] [--json]
Saída 1 se alguma bateria falhar; 2 se faltar bash ou GNU sed."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, os, platform, re, shutil, stat, subprocess, sys, tempfile, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

def achar_bash():
    if os.name == "nt":
        # locais do Git for Windows derivados das variáveis do sistema (o instalador respeita a pasta escolhida);
        # sem a variável, vale o local padrão. Assim um teste consegue isolar todos os locais.
        pf = os.environ.get("ProgramFiles", r"C:\Program Files")
        pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        local = os.environ.get("LOCALAPPDATA")
        candidatos = [Path(pf) / "Git" / "bin" / "bash.exe", Path(pf86) / "Git" / "bin" / "bash.exe"]
        if local: candidatos.append(Path(local) / "Programs" / "Git" / "bin" / "bash.exe")
        for c in candidatos:
            if c.exists(): return str(c)
        # o bash.exe de System32 é o do WSL, outro ambiente: não serve
        w = shutil.which("bash")
        if w and "system32" not in w.lower(): return w
        return None
    return shutil.which("bash")

def escrever_shim(pasta, nome, destino):
    p = pasta / nome
    p.write_text(f'#!/bin/sh\nexec "{destino}" "$@"\n', encoding="utf-8", newline="\n")
    p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

def descobrir():
    testes = sorted((RAIZ / ".claude" / "skills").glob("*/examples/test-*.sh")) + sorted((RAIZ / "examples").glob("test-*.sh"))
    py = sorted((RAIZ / "examples").glob("test-*.py"))
    return testes, py

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--filtro"); ap.add_argument("--listar", action="store_true"); ap.add_argument("--falha-rapida", action="store_true")
    ap.add_argument("--forcar-shim", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    sh, py = descobrir()
    if a.filtro: sh = [t for t in sh if a.filtro in t.name]; py = [t for t in py if a.filtro in t.name]
    if not sh and not py: print(f"nenhuma bateria com o filtro ‘{a.filtro}’"); sys.exit(2)
    if a.listar:
        try:
            for t in sh + py: print(t.relative_to(RAIZ).as_posix())
        except BrokenPipeError:  # uso normal: ... --listar | head
            pass
        return
    bash = achar_bash()
    if sh and not bash:
        print("ERRO: bash não encontrado. No Windows instale o Git for Windows (traz o Git Bash); no Linux e macOS o bash já existe."); sys.exit(2)
    shims = Path(tempfile.mkdtemp(prefix="harness-shims-"))
    avisos = []
    if a.forcar_shim or os.environ.get("HARNESS_FORCAR_SHIM") == "1" or not shutil.which("python3"):
        escrever_shim(shims, "python3", Path(sys.executable).as_posix()); avisos.append(f"shim python3 -> {Path(sys.executable).as_posix()}")
    if platform.system() == "Darwin" and (sh or True):
        gsed = shutil.which("gsed")
        if gsed: escrever_shim(shims, "sed", gsed); avisos.append("shim sed -> GNU sed (gsed)")
        elif sh:
            print("ERRO: as baterias usam 'sed -i' do GNU e o macOS traz o sed do BSD. Instale com: brew install gnu-sed"); shutil.rmtree(shims, ignore_errors=True); sys.exit(2)
    env = dict(os.environ, PATH=str(shims) + os.pathsep + os.environ.get("PATH", ""))
    env.pop("HARNESS_GATE_CONFIG", None)  # o CI define para o gate; dentro das baterias (pastas temporárias) o arquivo não existe
    res, falhou = [], False
    for t in sh + py:
        t0 = time.time()
        cmd = [bash, t.as_posix()] if t.suffix == ".sh" else [sys.executable, str(t)]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, cwd=str(RAIZ))
        saida = (p.stdout or "") + (p.stderr or "")
        passou = p.returncode == 0 and "Todos os casos passaram" in saida
        casos = len(re.findall(r"(?m)^OK\b", saida))
        falhas = [l for l in saida.splitlines() if l.startswith("FALHA")][:3]
        if not passou and not falhas:  # bateria que encerrou sem linha FALHA (erro de shell, exit inesperado): mostra o fim da saída
            falhas = [f"(sem linha FALHA; exit {p.returncode}; fim da saída)"] + [l[:160] for l in saida.splitlines() if l.strip()][-5:]
        res.append({"bateria": t.name, "ok": passou, "casos": casos, "segundos": round(time.time() - t0, 1), "falhas": falhas})
        if not passou:
            falhou = True
            if a.falha_rapida: break
    shutil.rmtree(shims, ignore_errors=True)
    if a.json: print(json.dumps({"baterias": res, "avisos": avisos}, ensure_ascii=False, indent=1))
    else:
        for x in avisos: print(f"[{x}]")
        for x in res:
            print(f"{'OK   ' if x['ok'] else 'FALHA'} {x['bateria']:<28} {x['casos']:>3} casos  {x['segundos']:>5}s")
            for f in x["falhas"]: print(f"      {f}")
        print(f"\n{sum(1 for x in res if x['ok'])} de {len(res)} baterias · {sum(x['casos'] for x in res)} casos")
    sys.exit(1 if falhou else 0)

if __name__ == "__main__":
    main()
