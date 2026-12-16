#!/usr/bin/env python3
"""Guardrail determinístico do harness (hook PreToolUse + UserPromptSubmit).
Exit 2 = bloqueia a ação e devolve o motivo ao Claude. Não depende do modelo "obedecer".
Escape hatch para o dono do harness: HARNESS_ADMIN=1 (só libera edição de .claude/ e CLAUDE.md)."""
import json, ntpath, os, re, shlex, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from scanner import scan_text, fmt, CFG

PROJECT_STR = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
_WIN = re.compile(r"^(?:[A-Za-z]:[\\/]|[\\/]{2}[^\\/]+[\\/])")

def _win_like(s):
    return bool(_WIN.match(str(s)))

NT = os.name == "nt" or _win_like(PROJECT_STR)
PROJECT = Path(PROJECT_STR) if (_win_like(PROJECT_STR) and os.name != "nt") else Path(PROJECT_STR).resolve()

def proj_rel(p):
    """Caminho relativo ao projeto em forma posix (com /), ou None se estiver fora. Igual em qualquer SO:
    caminhos com letra de unidade, UNC ou barra invertida são tratados com ntpath (lexical, sem diferenciar maiúsculas)."""
    s = str(p)
    if NT or _win_like(s) or "\\" in s:
        full = s if (ntpath.isabs(s) or _win_like(s)) else ntpath.join(PROJECT_STR, s)
        if os.name == "nt":
            full = os.path.realpath(full)
        # realpath expande nomes curtos 8.3 e junctions: a base precisa passar pela mesma normalização do candidato
        base = ntpath.normpath(os.path.realpath(PROJECT_STR) if os.name == "nt" else PROJECT_STR).rstrip("\\")
        cand = ntpath.normpath(full)
        if cand.lower() == base.lower(): return ""
        if cand.lower().startswith(base.lower() + "\\"): return cand[len(base) + 1:].replace("\\", "/")
        return None
    q = Path(s).expanduser()
    if not q.is_absolute(): q = PROJECT / q
    try: return q.resolve().relative_to(PROJECT).as_posix()
    except Exception: return None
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

TRACE = Path(os.environ.get("HARNESS_TRACE_FILE") or (Path(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp") / "harness-trace.jsonl"))
_SESSAO = ""
_SKILL_MD = re.compile(r"(?:^|[\\/])skills[\\/]([\w-]+)[\\/]SKILL\.md$")
_VERIFICADOR = re.compile(r"\b([a-z_]+_check|check_handoff|gate|skill_lint|sec_catalog|sec_run|sec_triage|repeat_runs|skill_eval)\.py\b")

def _versao():
    for c in (Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json",):
        try: return json.loads(c.read_text(encoding="utf-8")).get("version", "?")
        except Exception: pass
    return "fonte"

def _limpa(x, n=60):
    return re.sub(r"[^\w:.-]", "", str(x or ""))[:n]

def trace(evento, nome="", extra=None):
    """Trajetória e uso, SEM conteúdo: nunca grava prompt, argumentos de comando nem conteúdo de arquivo.
    Só nomes de ferramenta, de skill, de verificador e categoria de bloqueio. Falha aqui nunca muda a decisão."""
    try:
        import datetime, hashlib
        rec = {"ts": datetime.datetime.now().isoformat(timespec="seconds"), "sessao": _SESSAO, "versao": _versao(),
               "evento": evento, "nome": _limpa(nome)}
        if extra: rec.update({k: _limpa(v, 50) for k, v in extra.items()})
        with open(TRACE, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass

def classificar(data):
    """Transforma a chamada em eventos de trajetória, sem conteúdo."""
    ev, tool, tin = data.get("hook_event_name"), data.get("tool_name", ""), data.get("tool_input", {}) or {}
    if ev == "UserPromptSubmit":
        prompt = str(data.get("prompt", "") or "")
        m = re.match(r"^/([\w:-]{1,40})(?:\s|$)", prompt)
        trace("prompt", "", {"comando": m.group(1)} if m else None)
        return
    trace("ferramenta", tool)
    if tool == "Skill":
        trace("skill", tin.get("skill") or tin.get("command") or tin.get("name"), {"origem": "agente"})
    elif tool == "Task":
        trace("subagente", tin.get("subagent_type"))
    elif tool in ("Read",):
        m = _SKILL_MD.search(str(tin.get("file_path") or ""))
        if m: trace("skill_md", m.group(1))
    elif tool in ("Bash", "PowerShell"):
        m = _VERIFICADOR.search(str(tin.get("command") or ""))
        if m: trace("verificador", m.group(1))

def block(msg):
    trace("bloqueio", "", {"categoria": re.split(r"[(\n]", msg)[0].strip()})
    registrar("PreToolUse/UserPromptSubmit", "BLOQUEADO", msg[:80])
    sys.stderr.buffer.write(f"[HARNESS · BLOQUEADO] {msg}\n".encode("utf-8"))
    sys.stderr.flush()
    sys.exit(2)

def inside(p):
    return proj_rel(p) is not None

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
    rel = proj_rel(p)
    if rel is None:
        block(f"{tool}: caminho fora do projeto ({p}). O agente só opera dentro de {PROJECT_STR}.")
    if SENSITIVE_PATH.search(rel) and not SAFE_ENV.search(rel):
        block(f"{tool}: arquivo sensível ({rel}). Use variáveis de ambiente/secret manager; nunca leia nem grave segredos.")
    if writing and not ADMIN and (rel.lower().startswith(".claude/") or rel.lower() == "claude.md" or rel.lower().startswith(".github/workflows/")):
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
READ_SECRET = re.compile(r"\b(cat|less|more|head|tail|cp|mv|grep|rg|sed|awk|source|bat|xxd|base64|type|Get-Content|gc|Select-String|sls|Copy-Item|Move-Item|copy|move|xcopy)\b[^|;&]*"
                         r"(\.env(?!\.(example|sample|template))\b|\.pem\b|\.key\b|id_rsa|\.aws/|\.ssh/|\.kube/|credentials|\.npmrc|\.netrc|\.tfstate|\.tfvars)", re.I)
INFRA = re.compile(r"\b(kubectl|helm|terraform|aws|gcloud|az|psql|mysql|mongosh|redis-cli|sqlcmd|pg_dump|mysqldump|heroku|vercel|fly|serverless|sls)\b")

def current_branch():
    try:
        return subprocess.run(["git", "-C", str(PROJECT), "branch", "--show-current"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()
    except Exception:
        return ""

GIT_TIMEOUT_S = 5  # consulta local ao git; se demorar, vale só a lista protected_branches (nunca libera nada a mais)

def default_branch():
    """Branch principal do repositório: o que origin/HEAD aponta (trunk, master, main ou qualquer nome).
    Só leitura local, sem rede. Sem origin/HEAD (sem remoto, ou clone sem a referência) devolve '' e vale
    só a lista protected_branches. Erro ou demora nunca reduz a proteção: a detecção apenas soma nomes."""
    try:
        r = subprocess.run(["git", "-C", str(PROJECT), "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=GIT_TIMEOUT_S)
        ref = r.stdout.strip()
    except Exception:
        return ""
    return ref.split("/", 1)[1] if ref.startswith("origin/") else ""

SEGMENTO_CMD = re.compile(r"&&|\|\||[;|\n]")  # separadores de comando: ; && || | e quebra de linha
# Opções globais que o git aceita ANTES do subcomando: -C x, -c k=v, --git-dir=x ou --git-dir x, --no-pager etc.
# Sem isso, 'git -C pasta push origin main' escapava de todas as regras de branch protegida.
_VALOR = r"""(?:"[^"]*"|'[^']*'|\S+)"""
GIT_OPCOES = (rf"(?:\s+(?:-[Cc]\s+{_VALOR}|--(?:git-dir|work-tree|namespace|exec-path|super-prefix|config-env)(?:=\S+|\s+{_VALOR})"
              r"|--[\w-]+(?:=\S+)?|-[pP]))*")
GIT_SUBCOMANDO = re.compile(rf"\bgit{GIT_OPCOES}\s+(push|commit|merge)\b")
GIT_PUSH = re.compile(rf"\bgit{GIT_OPCOES}\s+push\b(.*)")
TODOS_OS_BRANCHES = "*"  # marcador: push --all ou --mirror atinge também o branch protegido sem nomeá-lo

def push_destinations(cmd):
    """Nomes de branch que cada 'git push' do comando atinge (PC-018). Olha só os argumentos do próprio push,
    um segmento por vez, então '--base main' de um 'gh pr create' encadeado não conta. Opções ficam de fora;
    'origem:destino' vale o destino; '+x' e 'refs/heads/x' viram 'x'. Na dúvida inclui o argumento: erra para bloquear."""
    destinos = []
    for seg in SEGMENTO_CMD.split(cmd):
        m = GIT_PUSH.search(seg)
        if not m: continue
        try: toks = shlex.split(m.group(1), posix=True)
        except ValueError: toks = m.group(1).split()
        for t in toks:
            if t in ("--all", "--mirror"): destinos.append(TODOS_OS_BRANCHES); continue
            if t.startswith("-"): continue
            ref = t.lstrip("+")
            if ":" in ref: ref = ref.split(":", 1)[1]
            destinos.append(ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ref)
    return destinos

def protected_branches():
    """Lista configurada em harness.config.json mais o branch principal detectado."""
    prot = set(CFG.get("protected_branches", []))
    principal = default_branch()
    if principal: prot.add(principal)
    return prot

def _normalizar(cmd):
    """Desfaz ofuscações triviais antes de aplicar as regras: aspas vazias (c""url, .e''nv), crases do PowerShell
    e circunflexo do cmd. Não é um sandbox: ofuscação mais elaborada continua possível (ver docs/guardrails/limites-do-guard.md)."""
    c = re.sub(r"(\"\"|'')", "", cmd)
    c = re.sub(r"[`^]", "", c)
    return c.replace("\\", "/")  # só para casar regras: C:\\x\\.kube\\config vira C:/x/.kube/config

REDE = re.compile(r"\b(curl|wget|http|httpie|Invoke-WebRequest|Invoke-RestMethod|iwr|irm|Start-BitsTransfer|bitsadmin|certutil)\b", re.I)
INLINE_REDE = re.compile(r"\b(python3?|py|node|deno|bun|ruby|perl|php)\b[^|;&]*\s-(c|e|r|Command)\b[^|;&]*"
                         r"(urlopen|urllib|requests|httpx|http\.client|socket|fetch\(|axios|XMLHttpRequest|net/http|Net::HTTP|WebClient|HttpClient)", re.I)
CODIFICADO = re.compile(r"(-EncodedCommand\b|\s-enc\s|FromBase64String|base64\s+(-d|--decode)\b[^|;&]*\|\s*(sh|bash|zsh|iex|Invoke-Expression|powershell|pwsh)|\|\s*(iex|Invoke-Expression)\b)", re.I)

def check_bash(cmd):
    cmd = _normalizar(cmd)
    if CODIFICADO.search(cmd): block("Bash: comando codificado ou executado a partir de texto (base64, -EncodedCommand, iex). Escreva o comando de forma explícita.")
    if INLINE_REDE.search(cmd):
        hosts_inline = re.findall(r"https?://([^/\s:'\"]+)", cmd)
        permitidos = set(CFG.get("allowed_domains", ["localhost", "127.0.0.1"]))
        if not hosts_inline or any(not any(h == a or h.endswith("." + a) for a in permitidos) for h in hosts_inline):
            block("Bash: código inline de interpretador com acesso à rede e destino não verificável ou fora de allowed_domains.")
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
    if REDE.search(cmd):
        for host in re.findall(r"https?://([^/\s:'\"]+)", cmd):
            if not any(host == a or host.endswith("." + a) for a in allowed):
                block(f"Bash: requisição para domínio não permitido ({host}). Ajuste allowed_domains via PR se for legítimo.")
    # branches protegidas
    if GIT_SUBCOMANDO.search(cmd):
        br = current_branch()
        prot = protected_branches()
        if br in prot: block(f"Bash: operação git na branch protegida '{br}'. Crie branch de feature (git checkout -b feat/...).")
        destinos = push_destinations(cmd)
        if TODOS_OS_BRANCHES in destinos: block("Bash: push de todos os branches (--all ou --mirror) inclui o branch protegido. Envie só o seu branch e abra PR.")
        if any(d in prot for d in destinos):
            block("Bash: push direcionado a branch protegida. Abra PR.")
    # caminhos fora do projeto
    try: toks = shlex.split(cmd, posix=True)
    except ValueError: toks = cmd.split()
    for t in toks:
        if re.match(r"^(~|/(home|Users|root|etc|var|mnt|opt|usr/local|srv))(/|$)", t) and not inside(t) and not t.startswith(("/mnt/user-data",)):
            block(f"Bash: caminho fora do projeto ({t}).")
        if (re.match(r"^[A-Za-z]:/", t) or re.match(r"^//[^/]", t)) and not inside(t):
            block(f"Bash: caminho fora do projeto ({t}).")
        if ".." in t.split("/") and not inside(t):
            block(f"Bash: caminho escapa do projeto ({t}).")
    if re.search(r"\bgit\s+commit\b", cmd):
        diff = subprocess.run(["git", "-C", str(PROJECT), "diff", "--cached", "-U0", "--no-color"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        txt = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
        f = [x for x in scan_text(txt) if x[0] == "high"]
        if f: block("Commit bloqueado: segredo/PII no diff staged:\n" + fmt(f))

KNOWN_OK = {"TodoWrite", "WebSearch", "WebFetch", "Task", "Skill", "ExitPlanMode", "AskUserQuestion"}

def main():
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        data = json.loads(raw) if raw.strip() else None
    except Exception:
        data = None
    if not isinstance(data, dict):
        block("entrada do hook ilegível; ação bloqueada por segurança (falha fechada).")
    registrar("chamada", "recebida", f"{data.get('hook_event_name', '?')} {data.get('tool_name', '-')}")
    global _SESSAO
    try:
        import hashlib
        _SESSAO = hashlib.sha1(str(data.get("session_id", "")).encode("utf-8")).hexdigest()[:10] if data.get("session_id") else "sem-sessao"
        classificar(data)
    except Exception:
        pass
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
