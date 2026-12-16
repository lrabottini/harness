#!/usr/bin/env python3
"""Scanner de segredos e PII (LGPD). Uso como biblioteca (guard.py) ou CLI:
   scanner.py --staged | --repo | arquivo1 arquivo2 ...
Marcador de dado sintético (só PII, nunca segredo): `harness:allow-synthetic` na mesma linha."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import json, re, subprocess, sys
from pathlib import Path

ALLOW = "harness:allow-synthetic"
def _carregar_config():
    """Ordem: configuração do projeto do time, depois a do harness local, depois o padrão do plugin."""
    import os
    candidatos = [
        Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())) / ".claude" / "harness.config.json",
        Path(__file__).parent.parent / "harness.config.json",
        Path(__file__).parent.parent / "defaults" / "harness.config.json",
    ]
    for c in candidatos:
        try:
            return json.loads(c.read_text(encoding="utf-8"))
        except Exception:
            continue
    return {}
CFG = _carregar_config()
SAFE_MAIL = set(CFG.get("allowed_email_domains", ["example.com"]))

GIT_TIMEOUT_S = 5  # consulta local ao git; se demorar, vale só a lista protected_branches (nunca libera nada a mais)

def default_branch(project):
    """Branch principal do repositório: o que origin/HEAD aponta (trunk, master, main ou qualquer nome).
    Só leitura local, sem rede. Sem origin/HEAD (sem remoto, ou clone sem a referência) devolve '' e vale
    só a lista protected_branches. Erro ou demora nunca reduz a proteção: a detecção apenas soma nomes.
    Fonte única da regra: usada pelo guard (agente) e pelos hooks do git (qualquer cliente)."""
    try:
        r = subprocess.run(["git", "-C", str(project), "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=GIT_TIMEOUT_S)
        ref = r.stdout.strip()
    except Exception:
        return ""
    return ref.split("/", 1)[1] if ref.startswith("origin/") else ""

def protected_branches(project):
    """Lista configurada em harness.config.json mais o branch principal detectado."""
    prot = set(CFG.get("protected_branches", []))
    principal = default_branch(project)
    if principal: prot.add(principal)
    return prot

def _cpf_ok(d):
    if len(d) != 11 or d == d[0] * 11: return False
    for n in (9, 10):
        s = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if (s * 10 % 11) % 10 != int(d[n]): return False
    return True

def _cnpj_ok(d):
    if len(d) != 14 or d == d[0] * 14: return False
    def dv(b):
        w = [5,4,3,2,9,8,7,6,5,4,3,2] if len(b) == 12 else [6,5,4,3,2,9,8,7,6,5,4,3,2]
        r = sum(int(x) * y for x, y in zip(b, w)) % 11
        return 0 if r < 2 else 11 - r
    return int(d[12]) == dv(d[:12]) and int(d[13]) == dv(d[:13])

def _luhn_ok(d):
    if not 13 <= len(d) <= 19 or d == d[0] * len(d): return False
    s = 0
    for i, ch in enumerate(reversed(d)):
        n = int(ch)
        if i % 2: n = n * 2 - 9 if n * 2 > 9 else n * 2
        s += n
    return s % 10 == 0

SECRETS = [
    ("AWS access key", r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("Chave privada", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY"),
    ("GitHub token", r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    ("Slack token", r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    ("API key (sk-)", r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    ("JWT", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ("Connection string com credencial", r"\b[a-z][a-z0-9+.-]*://[^\s:/@'\"]+:[^\s@'\"]{3,}@[^\s/'\"]+"),
    ("Credencial hardcoded", r"(?i)\b(password|passwd|senha|secret|token|api[_-]?key|client[_-]?secret)\b\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
]
PLACEHOLDER = re.compile(r"(?i)(changeme|example|exemplo|<[^>]+>|\$\{|\{\{|process\.env|os\.environ|getenv|your[_-]|xxx|\*{3,}|dummy|placeholder|redacted)")

def scan_text(text):
    """Retorna lista de (nivel, categoria, linha, trecho_mascarado). nivel: high|info"""
    out = []
    for ln, line in enumerate(text.splitlines(), 1):
        synthetic = ALLOW in line
        for name, rx in SECRETS:
            m = re.search(rx, line)
            if m and not PLACEHOLDER.search(m.group(0)):
                out.append(("high", name, ln, m.group(0)[:6] + "…"))
        if synthetic:
            continue
        for m in re.finditer(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)", line):
            if _cpf_ok(re.sub(r"\D", "", m.group(0))): out.append(("high", "CPF válido", ln, m.group(0)[:3] + ".***"))
        for m in re.finditer(r"(?<!\d)\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}(?!\d)", line):
            if _cnpj_ok(re.sub(r"\D", "", m.group(0))): out.append(("high", "CNPJ válido", ln, m.group(0)[:2] + ".***"))
        for m in re.finditer(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)", line):
            if _luhn_ok(re.sub(r"\D", "", m.group(0))): out.append(("high", "Cartão (Luhn)", ln, "****"))
        for m in re.finditer(r"(?<![\w.])[A-Za-z0-9][A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b", line):  # parte local com 2+ caracteres: exclui decoradores como @pytest.mark.skip
            dom = m.group(1).lower()
            if not any(dom == s or dom.endswith("." + s) for s in SAFE_MAIL):
                out.append(("high", "E-mail real (PII)", ln, "***@" + dom))
        if re.search(r"(?<!\d)(?:\+?55\s?)?\(?\d{2}\)?\s?9\d{4}-?\d{4}(?!\d)", line):
            out.append(("info", "Telefone BR (revisar)", ln, "(**) *****-****"))
    return out

def fmt(findings):
    return "\n".join(f"  - linha {l}: {c} ({s})" for _, c, l, s in findings)

def _cli():
    args = sys.argv[1:] or ["--staged"]
    if args[0] == "--staged":
        diff = subprocess.run(["git", "diff", "--cached", "-U0", "--no-color"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        text = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
        f = [x for x in scan_text(text) if x[0] == "high"]
        if f:
            print("PII/segredo no diff staged:\n" + fmt(f)); sys.exit(1)
        return
    files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.split() if args[0] == "--repo" else args
    bad = False
    for fp in files:
        p = Path(fp)
        if not p.is_file() or p.stat().st_size > 2_000_000: continue
        try: txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception: continue
        f = [x for x in scan_text(txt) if x[0] == "high"]
        if f: bad = True; print(f"{fp}:\n{fmt(f)}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    _cli()
