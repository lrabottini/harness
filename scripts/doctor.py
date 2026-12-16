#!/usr/bin/env python3
"""Diagnóstico do harness no seu computador: Python, git, Claude Code, hooks registrados e funcionando, e política gerenciada.
Igual em Windows, macOS e Linux. Não altera nada.

Uso: doctor.py [--projeto DIR] [--home DIR] [--completo] [--json]
Estados: OK · AVISO (funciona, mas vale corrigir) · FALHA (o harness não protege ou não roda) · N/A.
Saída 1 se houver FALHA. --completo roda também o linter, o critério de referências e a governança, se estiverem ao lado."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, hashlib, importlib.util, json, os, platform, shutil, subprocess, sys, tempfile
from pathlib import Path

SELF = Path(__file__).resolve()

def carregar(nome):
    spec = importlib.util.spec_from_file_location(nome.replace("-", "_"), SELF.parent / f"{nome}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projeto", default="."); ap.add_argument("--home"); ap.add_argument("--completo", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    ih = carregar("instalar-hooks")
    res = []
    def r(nome, estado, detalhe=""): res.append({"item": nome, "estado": estado, "detalhe": detalhe})
    home = Path(a.home) if a.home else Path.home(); proj = Path(a.projeto).resolve()

    v = sys.version_info
    r("Python", "OK" if v >= (3, 9) else "FALHA", f"{platform.python_version()} em {platform.system()} · {sys.executable}" + ("" if v >= (3, 9) else " (o harness exige 3.9 ou superior)"))
    r("git", "OK" if shutil.which("git") else "AVISO", shutil.which("git") or "fora do PATH: necessário para commits, PRs e o gate")
    r("bash", "OK" if shutil.which("bash") else "AVISO", (shutil.which("bash") or "ausente") + " · só é necessário para rodar as baterias de teste do harness (no Windows, o Git Bash)")
    ver = ih.versao_claude(None)
    if shutil.which("claude"):
        r("Claude Code", "OK" if ver and ver >= ih.MIN_ONFAILURE else "AVISO", ("versão " + ".".join(map(str, ver)) if ver else "versão não detectada") + (f" · onFailure exige {'.'.join(map(str, ih.MIN_ONFAILURE))} ou superior" if not ver or ver < ih.MIN_ONFAILURE else ""))
    else: r("Claude Code", "AVISO", "comando 'claude' fora do PATH (não foi possível checar a versão)")

    # hooks registrados
    escopos = [("usuário", home / ".claude" / "settings.json"), ("projeto", proj / ".claude" / "settings.json"), ("projeto-local", proj / ".claude" / "settings.local.json")]
    ok_n, legado_n = 0, 0
    for nome, p in escopos:
        if not p.exists(): r(f"Hooks · {nome}", "N/A", f"{p} não existe"); continue
        try: cfg = json.loads(p.read_text(encoding="utf-8") or "{}")
        except Exception as e: r(f"Hooks · {nome}", "FALHA", f"{p} não é JSON válido: {e}"); continue
        nossos = [h for ev in cfg.get("hooks", {}).values() for g in ev for h in g.get("hooks", []) if ih.eh_nosso(h)]
        if not nossos: r(f"Hooks · {nome}", "N/A", "sem hooks do harness"); continue
        for h in nossos:
            if not h.get("args"):
                legado_n += 1; r(f"Hooks · {nome}", "AVISO", f"forma antiga (shell): {h.get('command', '')[:70]}. Depende do SO. Rode scripts/instalar-hooks.py."); continue
            exe = h.get("command", "")
            if not (Path(exe).exists() or shutil.which(exe)): r(f"Hooks · {nome}", "FALHA", f"interpretador não existe: {exe}"); continue
            alvo = h["args"][0].replace("${CLAUDE_PROJECT_DIR}", str(proj))
            if not Path(alvo).exists(): r(f"Hooks · {nome}", "FALHA", f"guard não existe: {alvo}"); continue
            tmp = Path(tempfile.mkdtemp())
            b, l, x = ih.sonda(exe, h["args"], proj if "${CLAUDE_PROJECT_DIR}" in h["args"][0] else tmp)
            if (b, l, x) == (2, 0, 2):
                ok_n += 1
                r(f"Hooks · {nome}", "OK" if h.get("onFailure") == "block" else "AVISO", "bloqueia .env, libera README e bloqueia entrada inválida" + ("" if h.get("onFailure") == "block" else " · SEM onFailure=block: se o guard não iniciar, a ação passa"))
            else: r(f"Hooks · {nome}", "FALHA", f"sonda falhou: .env→{b} (2), README→{l} (0), entrada inválida→{x} (2)")
            shutil.rmtree(tmp, ignore_errors=True)
    if ok_n == 0:
        r("Guard ativo", "FALHA", "nenhum hook do harness funcionando. Rode: python scripts/instalar-hooks.py --escopo usuario  (ou instalar-harness.py no projeto). Hooks de plugin antigo (2.1.x) não são visíveis aqui.")
    else: r("Guard ativo", "OK", f"{ok_n} handler(s) funcionando")

    # guard instalado x fonte
    marca = home / ".claude" / "harness" / "VERSAO"
    if marca.exists():
        fonte = ih.achar_fonte(None)
        if fonte:
            h = hashlib.sha256((fonte / "guard.py").read_bytes()).hexdigest()[:16]
            r("Guard instalado", "OK" if marca.read_text(encoding="utf-8").strip() == h else "AVISO", "igual à fonte" if marca.read_text(encoding="utf-8").strip() == h else "diferente da fonte: rode instalar-hooks.py para atualizar")

    # política gerenciada
    sistema = platform.system()
    caminho = {"Windows": r"C:\Program Files\ClaudeCode\managed-settings.json", "Darwin": "/Library/Application Support/ClaudeCode/managed-settings.json"}.get(sistema, "/etc/claude-code/managed-settings.json")
    if Path(caminho).exists():
        try: t = json.loads(Path(caminho).read_text(encoding="utf-8")); r("Política gerenciada", "OK", f"{caminho} · allowManagedHooksOnly={t.get('allowManagedHooksOnly', False)}")
        except Exception: r("Política gerenciada", "AVISO", f"{caminho} existe mas não pôde ser lida")
    else: r("Política gerenciada", "N/A", f"sem {caminho} (a imposição por política é opcional; veja docs/guardrails/enforcement.md)")

    # nomes de ferramenta observados
    tr = Path(os.environ.get("HARNESS_TRACE_FILE") or (Path(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp") / "harness-trace.jsonl"))
    if tr.exists():
        eventos = []
        for l in tr.read_text(encoding="utf-8", errors="ignore").splitlines():
            try: e = json.loads(l)
            except ValueError: continue  # linha quebrada no trace não derruba o diagnóstico
            if isinstance(e, dict): eventos.append(e)
        nomes = sorted({e.get("nome", "") for e in eventos if e.get("evento") == "ferramenta"})
        # skill acionada por comando de barra chega como evento 'prompt' (campo comando), não como ferramenta Skill (PC-017)
        barras = sorted({e["comando"] for e in eventos if e.get("evento") == "prompt" and e.get("comando")})
        skill = " · a ferramenta Skill foi observada" if "Skill" in nomes else " · a ferramenta Skill (chamada pelo próprio agente) ainda não apareceu"
        r("Ferramentas observadas", "OK", ", ".join(n for n in nomes if n)[:200] + skill + (f" · comandos de barra: {', '.join(barras)[:200]}" if barras else ""))
    else: r("Ferramentas observadas", "N/A", "sem trace ainda (use o Claude Code com o guard ativo)")

    if a.completo:
        for nome, args in (("skill_lint", ["--root", str(SELF.parent.parent)]), ("refs_check", ["--root", str(SELF.parent.parent)]), ("governance_check", ["--root", str(SELF.parent.parent)])):
            s = SELF.parent / f"{nome}.py"
            if not s.exists(): r(nome, "N/A", "ausente"); continue
            p = subprocess.run([sys.executable, str(s)] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
            r(nome, "OK" if p.returncode == 0 else "FALHA", (p.stdout.strip().splitlines() or [""])[-1][:120])

    falhas = sum(1 for x in res if x["estado"] == "FALHA")
    if a.json: print(json.dumps({"itens": res, "falhas": falhas}, ensure_ascii=False, indent=1))
    else:
        for x in res: print(f"[{x['estado']:<5}] {x['item']:<24} {x['detalhe']}")
        print(f"\n{'Há ' + str(falhas) + ' falha(s).' if falhas else 'Sem falhas.'}")
    sys.exit(1 if falhas else 0)

if __name__ == "__main__":
    main()
