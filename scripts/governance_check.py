#!/usr/bin/env python3
"""Verificador de governança do repositório do harness: arquivos obrigatórios, dono real no CODEOWNERS, CI nos três sistemas,
neutralidade de SO da configuração versionada, deriva entre o exemplo de política e o settings.json, e decisões pendentes.

Uso: governance_check.py --root . [--today AAAA-MM-DD] [--all] [--json]
Saída 1 se houver bloqueante."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="."); ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = Path(a.root); hoje = datetime.strptime(a.today, "%Y-%m-%d").date()
    g = []
    def add(p, item, msg): g.append((p, item, msg))
    def ler(rel):
        f = root / rel
        return f.read_text(encoding="utf-8", errors="ignore") if f.exists() else None

    for rel in ("README.md", "CLAUDE.md", "SECURITY.md", "CONTRIBUTING.md", ".gitattributes", ".github/CODEOWNERS", ".github/pull_request_template.md", ".github/workflows/harness-selftest.yml"):
        if ler(rel) is None: add("bloqueante", rel, "arquivo obrigatório ausente")
    for rel in ("docs/instalacao.md", "docs/compatibilidade.md", "docs/onboarding.md", "docs/decisoes-pendentes.md", "docs/guardrails/enforcement.md", "docs/guardrails/limites-do-guard.md", "docs/guardrails/managed-settings.exemplo.json"):
        if ler(rel) is None: add("importante", rel, "documento esperado ausente")

    co = ler(".github/CODEOWNERS")
    if co is not None:
        linhas = [l.split("#")[0].strip() for l in co.splitlines() if l.split("#")[0].strip()]
        if "@sua-org" in co or "sua-org" in co: add("bloqueante", ".github/CODEOWNERS", "ainda tem o dono de exemplo ‘@sua-org/...’: sem dono real a revisão por dono não existe")
        donos = " ".join(linhas)
        cobre = lambda caminho: any(l.split()[0] in ("*", caminho, caminho.rstrip("/")) for l in linhas if l.split())
        for caminho in ("/.claude/", "/CLAUDE.md", "/.github/"):
            if not cobre(caminho): add("bloqueante", ".github/CODEOWNERS", f"nenhuma regra cobre {caminho} (nem ‘*’)")
        if not re.search(r"@\w", donos): add("bloqueante", ".github/CODEOWNERS", "nenhum dono (@usuario ou @org/time)")

    st = ler(".claude/settings.json")
    if st is not None:
        try: cfg = json.loads(st)
        except Exception: cfg = {}; add("bloqueante", ".claude/settings.json", "JSON inválido")
        if "hooks" in cfg: add("bloqueante", ".claude/settings.json", "hooks na configuração versionada: o comando de hook depende do SO e do interpretador de cada máquina. Hooks são registrados por scripts/instalar-hooks.py")
        ex = ler("docs/guardrails/managed-settings.exemplo.json")
        if ex is not None:
            try:
                d_ex = json.loads(ex).get("permissions", {}).get("deny", [])
                d_st = cfg.get("permissions", {}).get("deny", [])
                if set(d_ex) != set(d_st): add("importante", "docs/guardrails/managed-settings.exemplo.json", f"regras deny diferem do settings.json (só no exemplo: {len(set(d_ex)-set(d_st))}; só no settings: {len(set(d_st)-set(d_ex))}). Regenere o exemplo")
            except Exception: add("importante", "docs/guardrails/managed-settings.exemplo.json", "JSON inválido")
    for legado in (".claude/hooks/guard.cmd", ".claude/hooks/guard.sh"):
        if (root / legado).exists(): add("bloqueante", legado, "wrapper de SO obsoleto: o guard é registrado em forma exec por instalar-hooks.py")

    wf = root / ".github" / "workflows"
    for f in sorted(wf.glob("*.y*ml")) if wf.exists() else []:
        t = f.read_text(encoding="utf-8", errors="ignore")
        if not re.search(r"(?m)^on:|^\"on\":", t) or not re.search(r"(?m)^jobs:", t): add("bloqueante", f".github/workflows/{f.name}", "workflow sem ‘on:’ ou ‘jobs:’")
    st_wf = ler(".github/workflows/harness-selftest.yml")
    if st_wf is not None:
        for so in ("ubuntu", "windows", "macos"):
            if so not in st_wf: add("importante", ".github/workflows/harness-selftest.yml", f"a matriz não cobre {so}: o harness precisa valer nos três sistemas")
        if "run-all-tests.py" not in st_wf: add("importante", ".github/workflows/harness-selftest.yml", "o CI não usa scripts/run-all-tests.py")

    sec = ler("SECURITY.md")
    if sec is not None and re.search(r"<defina|TODO|@sua-org", sec): add("importante", "SECURITY.md", "ainda tem texto de preenchimento")

    dec = ler("docs/decisoes-pendentes.md")
    if not (root / "LICENSE").exists():
        if dec and re.search(r"Licen[cç]a", dec): add("desejável", "LICENSE", "decisão pendente registrada em docs/decisoes-pendentes.md (item 1)")
        else: add("importante", "LICENSE", "sem licença e sem decisão registrada: registre a decisão em docs/decisoes-pendentes.md")
    comp = ler("docs/compatibilidade.md")
    if comp:
        m = re.search(r"Data da verificação:\s*(\d{4}-\d{2}-\d{2})", comp)
        if not m: add("importante", "docs/compatibilidade.md", "sem a linha ‘Data da verificação: AAAA-MM-DD’")
        elif (hoje - datetime.strptime(m.group(1), "%Y-%m-%d").date()).days > 90: add("importante", "docs/compatibilidade.md", f"verificada há mais de 90 dias ({m.group(1)}): o Claude Code muda rápido, reconfira")

    g.sort(key=lambda x: (ORDER[x[0]], x[1]))
    cnt = Counter(p for p, _, _ in g)
    verdict = "GOVERNANÇA COM BLOQUEANTES" if cnt["bloqueante"] else ("GOVERNANÇA COM PENDÊNCIAS" if cnt["importante"] else "GOVERNANÇA EM DIA")
    if a.json: print(json.dumps({"contagem": cnt, "veredito": verdict, "itens": [{"prioridade": p, "item": i, "msg": m} for p, i, m in g]}, ensure_ascii=False, indent=1))
    else:
        print(f"# Governança em {root}\n{cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes · {cnt['desejável']} desejáveis → **{verdict}**\n")
        for p, i, m in g:
            if p != "desejável" or a.all: print(f"[{p}] {i}: {m}")
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
