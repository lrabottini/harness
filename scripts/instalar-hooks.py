#!/usr/bin/env python3
"""Registra o guard do harness como hook do Claude Code. Igual em Windows, macOS e Linux.

Forma exec (command + args, SEM shell): não há aspas, barras invertidas, 'python3' contra 'python' nem 'cmd' contra 'sh'.
O interpretador é o caminho absoluto do Python que roda este instalador. Com onFailure=block (Claude Code 2.1.295 ou
superior), se o guard não conseguir iniciar a ação é bloqueada, em vez de passar sem proteção.

Escopos:
  usuario        ~/.claude/settings.json. Copia o guard para ~/.claude/harness/ (caminho estável: o cache de plugin muda a cada versão).
  projeto-local  <projeto>/.claude/settings.local.json (por máquina, fora do git). Usa o guard do próprio projeto.
  saida          Só imprime (ou grava com --saida) o bloco "hooks" para configurações gerenciadas; exige --guard.

Uso: instalar-hooks.py --escopo usuario|projeto-local|saida [--projeto DIR] [--home DIR] [--guard CAMINHO]
        [--interpretador CAMINHO] [--timeout 10] [--versao-claude X.Y.Z] [--forcar-versao] [--sem-on-failure]
        [--remover] [--verificar] [--saida ARQUIVO] [--fonte DIR]
Códigos de saída: 0 ok · 1 verificação falhou · 2 erro de uso, configuração inválida ou versão insuficiente."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

MIN_ONFAILURE = (2, 1, 295)
SELF = Path(__file__).resolve()

def versao_claude(forcada):
    txt = forcada
    if not txt:
        exe = shutil.which("claude")
        if not exe: return None
        try: txt = subprocess.run([exe, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10).stdout
        except Exception: return None
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", txt or "")
    return tuple(int(x) for x in m.groups()) if m else None

def achar_fonte(explicita):
    cand = [Path(explicita)] if explicita else []
    cand += [SELF.parent.parent / ".claude" / "hooks", SELF.parent / "plugins" / "harness" / "hooks", SELF.parent / "hooks", SELF.parent.parent / "hooks"]
    for c in cand:
        if (c / "guard.py").exists() and (c / "scanner.py").exists(): return c
    return None

def eh_nosso(h):
    """Um handler é do harness se o comando ou algum argumento aponta para guard.py (ou os wrappers antigos)."""
    partes = [str(h.get("command", ""))] + [str(a) for a in (h.get("args") or [])]
    return any(re.search(r"guard\.(py|cmd|sh)\b", p) for p in partes)

def handler(py, guard, timeout, on_failure):
    h = {"type": "command", "command": py, "args": [guard], "timeout": timeout}
    if on_failure: h["onFailure"] = "block"
    return h

def aplicar(cfg, novo, remover):
    """Remove os handlers do harness (inclusive formas antigas) e, se não for remoção, acrescenta os novos. Preserva todo o resto."""
    hooks = cfg.setdefault("hooks", {})
    for ev in list(hooks):
        grupos = []
        for g in hooks[ev]:
            g = dict(g); g["hooks"] = [h for h in g.get("hooks", []) if not eh_nosso(h)]
            if g["hooks"]: grupos.append(g)
        if grupos: hooks[ev] = grupos
        else: del hooks[ev]
    if not remover:
        hooks.setdefault("UserPromptSubmit", []).append({"hooks": [novo]})
        hooks.setdefault("PreToolUse", []).append({"matcher": "*", "hooks": [novo]})
    if not hooks: cfg.pop("hooks", None)
    return cfg

def ler_json(p):
    if not p.exists(): return {}
    try:
        d = json.loads(p.read_text(encoding="utf-8") or "{}")
        if not isinstance(d, dict): raise ValueError("a raiz não é um objeto")
        return d
    except Exception as e:
        print(f"ERRO: {p} não é um JSON válido ({e}). Corrija o arquivo; nada foi alterado."); sys.exit(2)

def sonda(py, args, projeto):
    """Executa o handler como o Claude Code o faria (sem shell) e confere o bloqueio e a liberação."""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(projeto), HARNESS_TRACE_FILE=str(Path(projeto) / "sonda-trace.jsonl"))
    args = [a.replace("${CLAUDE_PROJECT_DIR}", str(projeto)) for a in args]
    def roda(payload):
        try: return subprocess.run([py] + args, input=payload, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=30).returncode
        except Exception as e: return f"não iniciou: {e}"
    bloq = roda(json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": ".env"}}))
    livre = roda(json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": "README.md"}}))
    lixo = roda("isto não é json")
    return bloq, livre, lixo

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--escopo", required=True, choices=["usuario", "projeto-local", "saida"])
    ap.add_argument("--projeto", default="."); ap.add_argument("--home"); ap.add_argument("--guard"); ap.add_argument("--fonte")
    ap.add_argument("--interpretador", default=sys.executable); ap.add_argument("--timeout", type=int, default=10)
    ap.add_argument("--versao-claude"); ap.add_argument("--forcar-versao", action="store_true"); ap.add_argument("--sem-on-failure", action="store_true")
    ap.add_argument("--remover", action="store_true"); ap.add_argument("--verificar", action="store_true"); ap.add_argument("--saida")
    a = ap.parse_args()
    ver = versao_claude(a.versao_claude)
    on_failure = not a.sem_on_failure
    if on_failure and ver and ver < MIN_ONFAILURE and not a.forcar_versao and not a.remover:
        print(f"ERRO: Claude Code {'.'.join(map(str, ver))} é anterior a {'.'.join(map(str, MIN_ONFAILURE))}, que traz onFailure (bloqueio quando o guard não inicia) e é a base deste instalador.\n"
              "Atualize o Claude Code. Para registrar mesmo assim, sem a garantia de bloqueio na falha, use --sem-on-failure --forcar-versao.")
        sys.exit(2)
    if on_failure and not ver and not a.remover:
        print("AVISO: não consegui detectar a versão do Claude Code ('claude' fora do PATH). Registro com onFailure=block (2.1.295 ou superior); em versão anterior o campo é ignorado e a falha do guard NÃO bloqueia.")
    if not on_failure and not a.remover:
        print("AVISO: registrando SEM onFailure=block. Se o guard não iniciar, a ação passa sem proteção.")
    py = str(a.interpretador)
    if not Path(py).exists() and not shutil.which(py):
        print(f"ERRO: interpretador não encontrado: {py}"); sys.exit(2)

    if a.escopo == "saida":
        if not a.guard: print("ERRO: --escopo saida exige --guard com o caminho absoluto do guard.py no destino."); sys.exit(2)
        cfg = aplicar({}, handler(py, a.guard, a.timeout, on_failure), a.remover)
        txt = json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
        if a.saida: Path(a.saida).write_text(txt, encoding="utf-8"); print(f"gravado {a.saida}")
        else: print(txt, end="")
        return

    if a.escopo == "usuario":
        home = Path(a.home) if a.home else Path.home()
        settings = home / ".claude" / "settings.json"
        destino = home / ".claude" / "harness"
        guard = destino / "hooks" / "guard.py"
        if not a.remover and not a.verificar:
            fonte = achar_fonte(a.fonte)
            if not fonte: print("ERRO: não achei guard.py e scanner.py ao lado deste instalador. Use --fonte DIR."); sys.exit(2)
            (destino / "hooks").mkdir(parents=True, exist_ok=True)
            for nome in ("guard.py", "scanner.py"): shutil.copy2(fonte / nome, destino / "hooks" / nome)
            cfgp = next((p for p in (fonte.parent / "harness.config.json", fonte.parent / "defaults" / "harness.config.json") if p.exists()), None)
            if cfgp: shutil.copy2(cfgp, destino / "harness.config.json")
            (destino / "VERSAO").write_text(hashlib.sha256((fonte / "guard.py").read_bytes()).hexdigest()[:16] + "\n", encoding="utf-8")
            print(f"guard copiado para {destino / 'hooks'}")
        args_guard = str(guard)
        projeto_sonda = Path(tempfile.mkdtemp())
    else:
        proj = Path(a.projeto).resolve()
        settings = proj / ".claude" / "settings.local.json"
        guard_real = proj / ".claude" / "hooks" / "guard.py"
        if not a.remover and not guard_real.exists(): print(f"ERRO: {guard_real} não existe. Rode antes instalar-harness.py neste projeto."); sys.exit(2)
        args_guard = "${CLAUDE_PROJECT_DIR}/.claude/hooks/guard.py"
        projeto_sonda = proj

    cfg = ler_json(settings)
    if a.verificar:
        nossos = [h for ev in cfg.get("hooks", {}).values() for g in ev for h in g.get("hooks", []) if eh_nosso(h)]
        if not nossos: print(f"FALHA: nenhum hook do harness em {settings}"); sys.exit(1)
        ruim = 0
        for h in nossos:
            exe = h.get("command", "")
            if not (Path(exe).exists() or shutil.which(exe)) or not h.get("args"): print(f"FALHA: handler fora da forma exec ou com interpretador inexistente: {h}"); ruim += 1; continue
            b, l, x = sonda(exe, h["args"], projeto_sonda)
            print(f"sonda: .env -> {b} (esperado 2) · README -> {l} (esperado 0) · entrada inválida -> {x} (esperado 2) · onFailure={h.get('onFailure', 'ausente')}")
            if (b, l, x) != (2, 0, 2): ruim += 1
        sys.exit(1 if ruim else 0)

    antes = json.dumps(cfg, sort_keys=True)
    cfg = aplicar(cfg, handler(py, args_guard, a.timeout, on_failure), a.remover)
    if json.dumps(cfg, sort_keys=True) == antes: print(f"sem mudanças em {settings}"); return
    settings.parent.mkdir(parents=True, exist_ok=True)
    if settings.exists():
        bak = settings.with_name(settings.name + ".bak")
        if not bak.exists(): shutil.copy2(settings, bak)
    settings.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(("hooks do harness removidos de " if a.remover else "hooks do harness registrados em ") + str(settings))
    if not a.remover: print("Reinicie o Claude Code (ou rode /hooks) para confirmar.")

if __name__ == "__main__":
    main()
