#!/usr/bin/env python3
"""Utilitários compartilhados para ler os traces do guard (JSONL sem conteúdo do usuário)."""
import json
from pathlib import Path

# verificador -> skill dona (usado pelo relatório de uso e pelos evals)
VERIFICADOR_SKILL = {
    "gap_check": "requirements-analysis", "spec_check": "spec-writing", "check_handoff": "solution-architecture",
    "scenarios_check": "test-scenarios", "tests_check": "test-implementation", "dev_check": "feature-development",
    "execution_check": "test-execution", "repeat_runs": "test-execution",
    "security_check": "security-testing", "sec_catalog": "security-testing", "sec_run": "security-testing", "sec_triage": "security-testing",
    "privacy_check": "lgpd-privacy-review", "review_check": "code-review", "docs_check": "product-technical-docs",
    "flow_check": "sdlc-flow", "papercut_check": "harness-feedback", "incident_check": "incident-response",
}

def nome_base(n):
    """'harness:spec-writing' (plugin) e 'spec-writing' são a mesma skill."""
    return str(n or "").split(":")[-1]

def carregar(caminho):
    """Lê um arquivo .jsonl ou todos os .jsonl de uma pasta. Linhas inválidas são ignoradas."""
    p = Path(caminho)
    arquivos = sorted(p.glob("*.jsonl")) if p.is_dir() else [p]
    out = []
    for f in arquivos:
        try:
            for linha in f.read_text(encoding="utf-8", errors="ignore").splitlines():
                try:
                    d = json.loads(linha)
                    if isinstance(d, dict): out.append(d)
                except Exception:
                    continue
        except OSError:
            continue
    return out

def por_sessao(eventos):
    s = {}
    for e in eventos:
        s.setdefault(e.get("sessao", "sem-sessao"), []).append(e)
    return s

def skill_carregada(e):
    return e.get("evento") in ("skill", "skill_md")
