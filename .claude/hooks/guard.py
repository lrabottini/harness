#!/usr/bin/env python3
"""Guardrail determinístico do harness (hook PreToolUse + UserPromptSubmit).
Exit 2 = bloqueia a ação e devolve o motivo ao Claude. Não depende do modelo "obedecer".
Escape hatch para o dono do harness: HARNESS_ADMIN=1 (só libera edição de .claude/ e CLAUDE.md)."""
import json, os, re, shlex, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from scanner import scan_text, fmt, CFG

PROJECT = Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())).resolve()
ADMIN = os.environ.get("HARNESS_ADMIN") == "1"

LOG = Path(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp") / "harness-hook.log"

def registrar(evento, decisao, motivo=""):
    """Log sem conteúdo do usuário: só evento, decisão e motivo, para diagnóstico."""
    try:
        import datetime
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')} {evento} {decisao} {motivo}\n")
    except Exception:
        pass

def block(msg):
    registrar("PreToolUse/UserPromptSubmit", "BLOQUEADO", msg[:80])
    sys.stderr.buffer.write(f"[HARNESS · BLOQUEADO] {msg}\n".encode("utf-8"))
    sys.stderr.flush()
    sys.exit(2)

def inside(p):
    try:
        Path(p).expanduser().resolve().relative_to(PROJECT); return True
    except Exception:
        return False

SENSITIVE_PATH = re.compile(
    r"(^|/)(\.env(\..*)?|\.npmrc|\.netrc|\.pypirc|id_rsa.*|id_ed25519.*|.*\.(pem|key|p12|pfx|jks|keystore)|"
    r"credentials(\.json)?|secrets?(/.*)?|\.aws/.*|\.ssh/.*|\.kube/.*|\.docker/config\.json|terraform\.tfstate.*|.*\.tfvars)$", re.I)
SAFE_ENV = re.compile(r"\.env\.(example|sample|template)$", re.I)

def check_prompt(data):
    f = [x for x in scan_text(data.get("prompt", "")) if x[0] == "high"]
    if f:
        block("O prompt contém segredo/PII (LGPD). Remova ou use dado sintético e reenvie:\n" + fmt(f))

def check_path(p, tool, writing):
    if not p: return
    rp = Path(p).expanduser()
    if not rp.is_absolute(): rp = PROJECT / rp
    rp = rp.resolve()
    if not inside(rp):
        block(f"{tool}: caminho fora do projeto ({rp}). O agente só opera dentro de {PROJECT}.")
    rel = str(rp.relative_to(PROJECT))
    if SENSITIVE_PATH.search(rel) and not SAFE_ENV.search(rel):
        block(f"{tool}: arquivo sensível ({rel}). Use variáveis de ambiente/secret manager; nunca leia nem grave segredos.")
    if writing and not ADMIN and (rel.startswith(".claude/") or rel == "CLAUDE.md" or rel.startswith(".github/workflows/")):
        block(f"{tool}: {rel} é parte do harness/CI e só pode ser alterado pelo dono do harness via PR.")

def check_content(data_in, tool):
    chunks = []
    for k in ("content", "new_string", "new_source"):
        if isinstance(data_in.get(k), str): chunks.append(data_in[k])
    for e in data_in.get("edits", []) or []:
        if isinstance(e, dict) and isinstance(e.get("new_string"), str): chunks.append(e["new_string"])
    f = [x for x in scan_text("\n".join(chunks)) if x[0] == "high"]
    if f:
        block(f"{tool}: o conteúdo a gravar contém segredo/PII real:\n{fmt(f)}\n"
              "Use variável de ambiente para segredos e dados sintéticos para PII "
              "(marque fixtures com o comentário `harness:allow-synthetic`).")

BASH_RULES = [
    (r"\brm\s+-[a-zA-Z]*(rf|fr)[a-zA-Z]*\s+(/|~|\$HOME|\*|\.\.?/?)(\s|$)", "rm -rf em caminho amplo/perigoso"),
    (r"\bgit\s+push\b.*(\s--force\b|\s-f\b|--force-with-lease)", "force push"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard (perda de trabalho)"),
    (r"\bgit\s+clean\s+-[a-z]*f", "git clean -f"),
    (r"--no-verify|--no-gpg-sign", "bypass de hooks/assinatura"),
    (r"\bsudo\b|\bsu\s+-", "elevação de privilégio"),
    (r"(curl|wget)[^|;]*\|\s*(sudo\s+)?(ba|z|da)?sh\b", "pipe de rede direto para shell"),
    (r"\bchmod\s+-R\s+777\b", "chmod -R 777"),
    (r"(?i)\b(drop|truncate)\s+(table|database|schema)\b", "DDL destrutivo"),
    (r"(?i)\bdelete\s+from\s+\w+\s*(;|$|\"|')", "DELETE sem WHERE"),
    (r"(^|[;&|]\s*)(printenv|env)\s*($|\||;|>)", "dump de variáveis de ambiente"),
    (r"(?i)\becho\s+.*\$\{?\w*(KEY|TOKEN|SECRET|PASSWORD|PASSWD)\w*", "impressão de segredo"),
    (r"\b(ssh|scp|sftp|rsync|nc|ncat|telnet)\b", "acesso remoto/exfiltração"),
    (r"\bterraform\s+(apply|destroy|import|state\s+rm)\b|\bkubectl\s+(apply|delete|exec|edit|patch|scale|rollout)\b|\bhelm\s+(install|upgrade|uninstall)\b|\bdocker\s+push\b",
     "operação de infraestrutura/deploy (somente via pipeline)"),
]
READ_SECRET = re.compile(r"\b(cat|less|more|head|tail|cp|mv|grep|rg|sed|awk|source|bat|xxd|base64)\b[^|;&]*"
                         r"(\.env(?!\.(example|sample|template))\b|\.pem\b|\.key\b|id_rsa|\.aws/|\.ssh/|\.kube/|credentials|\.npmrc|\.netrc|\.tfstate|\.tfvars)", re.I)
INFRA = re.compile(r"\b(kubectl|helm|terraform|aws|gcloud|az|psql|mysql|mongosh|redis-cli|sqlcmd|pg_dump|mysqldump|heroku|vercel|fly|serverless|sls)\b")

def current_branch():
    try:
        return subprocess.run(["git", "-C", str(PROJECT), "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
    except Exception:
        return ""

def check_bash(cmd):
    for rx, why in BASH_RULES:
        if re.search(rx, cmd): block(f"Bash: {why}.\nComando: {cmd[:200]}")
    if READ_SECRET.search(cmd): block("Bash: leitura de arquivo sensível/segredo.")
    prod = "|".join(map(re.escape, CFG.get("prod_patterns", ["prod"])))
    hosts = [h for h in CFG.get("prod_hosts", []) if h]
    if INFRA.search(cmd) and re.search(rf"(?i)(\b|[-_=./:])({prod})(\b|[-_=./:])", cmd):
        block("Bash: ferramenta de infra/dados apontando para ambiente de produção. Agentes só atuam em local/dev/CI efêmero.")
    if any(h in cmd for h in hosts): block("Bash: host de produção listado em prod_hosts.")
    if INFRA.search(cmd) and re.search(r"\b(aws|gcloud|az)\b", cmd):
        block("Bash: CLI de cloud não é permitido ao agente (acesso a contas/ambientes fora da aplicação). Use IaC via pipeline.")
    # rede: só domínios permitidos
    allowed = set(CFG.get("allowed_domains", ["localhost", "127.0.0.1"]))
    if re.search(r"\b(curl|wget|http|httpie|Invoke-WebRequest)\b", cmd):
        for host in re.findall(r"https?://([^/\s:'\"]+)", cmd):
            if not any(host == a or host.endswith("." + a) for a in allowed):
                block(f"Bash: requisição para domínio não permitido ({host}). Ajuste allowed_domains via PR se for legítimo.")
    # branches protegidas
    if re.search(r"\bgit\s+(push|commit|merge)\b", cmd):
        br = current_branch()
        prot = CFG.get("protected_branches", [])
        if br in prot: block(f"Bash: operação git na branch protegida '{br}'. Crie branch de feature (git checkout -b feat/...).")
        if re.search(r"\bgit\s+push\b", cmd) and any(re.search(rf"\b{re.escape(b)}\b", cmd) for b in prot):
            block("Bash: push direcionado a branch protegida. Abra PR.")
    # caminhos fora do projeto
    try: toks = shlex.split(cmd, posix=True)
    except ValueError: toks = cmd.split()
    for t in toks:
        if re.match(r"^(~|/(home|Users|root|etc|var|mnt|opt|usr/local|srv))(/|$)", t) and not inside(t) and not t.startswith(("/mnt/user-data",)):
            block(f"Bash: caminho fora do projeto ({t}).")
        if ".." in t.split("/") and not inside(PROJECT / t):
            block(f"Bash: caminho escapa do projeto ({t}).")
    if re.search(r"\bgit\s+commit\b", cmd):
        diff = subprocess.run(["git", "-C", str(PROJECT), "diff", "--cached", "-U0", "--no-color"], capture_output=True, text=True).stdout
        txt = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
        f = [x for x in scan_text(txt) if x[0] == "high"]
        if f: block("Commit bloqueado: segredo/PII no diff staged:\n" + fmt(f))

KNOWN_OK = {"TodoWrite", "WebSearch", "WebFetch", "Task", "ExitPlanMode", "AskUserQuestion"}

def main():
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        data = json.loads(raw) if raw.strip() else None
    except Exception:
        data = None
    if not isinstance(data, dict):
        block("entrada do hook ilegível; ação bloqueada por segurança (falha fechada).")
    registrar("chamada", "recebida", f"{data.get('hook_event_name', '?')} {data.get('tool_name', '-')}")
    ev, tool, tin = data.get("hook_event_name"), data.get("tool_name", ""), data.get("tool_input", {}) or {}
    if ev == "UserPromptSubmit": return check_prompt(data)
    if tool in ("Bash", "PowerShell"): return check_bash(tin.get("command", ""))
    if tool in ("Read", "Glob", "Grep"):
        return check_path(tin.get("file_path") or tin.get("path"), tool, False)
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        check_path(tin.get("file_path") or tin.get("notebook_path"), tool, True)
        return check_content(tin, tool)
    if tool not in KNOWN_OK:
        # ferramenta desconhecida: liberada, mas registrada para revisão
        registrar("ferramenta-nao-analisada", "LIBERADA", tool or "(sem nome)")

def _entrada():
    try:
        main()
    except SystemExit:
        raise
    except BaseException as e:
        registrar("erro", "BLOQUEADO", type(e).__name__)
        sys.stderr.buffer.write(f"[HARNESS · BLOQUEADO] erro interno no hook ({type(e).__name__}); ação bloqueada por segurança.\n".encode("utf-8"))
        sys.exit(2)

if __name__ == "__main__":
    _entrada()
