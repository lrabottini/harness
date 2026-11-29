#!/usr/bin/env python3
"""Normaliza os resultados das ferramentas de segurança e dos casos de abuso num único formato.

Uso:
  sec_run.py --feature-dir docs/specs/<f> [--semgrep F] [--gitleaks F] [--deps F] [--zap F]
             [--abuse-junit F] [--sbom F] [--schema schema/security-rules.json]
Saída: evidence/seguranca/achados-brutos.json (achados normalizados, casos de abuso executados e ausentes).
Não executa ferramentas: o agente roda cada uma (comandos em references/ferramentas.md) e entrega o arquivo JSON.
Formatos aceitos: Semgrep (--json), Gitleaks (--report-format json), relatório de dependências no formato
{"dependencies": [...]} (pip-audit, dotnet list package --vulnerable convertido, npm audit convertido), OWASP ZAP (JSON),
JUnit XML com os casos SEC no nome."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, shutil, sys, xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "security-rules.json"
SEV_DEP = {"CRITICAL": "critica", "HIGH": "alta", "MODERATE": "media", "MEDIUM": "media", "LOW": "baixa"}
SEV_SEMGREP = {"ERROR": "alta", "WARNING": "media", "INFO": "baixa"}
SEV_ZAP = {"3": "alta", "2": "media", "1": "baixa", "0": "baixa"}
PREFIX_TIPO = {"AUT": "autorizacao", "AUTH": "autenticacao", "INJ": "injecao", "XSS": "xss", "LGP": "lgpd",
               "CFG": "configuracao", "DEP": "dependencia", "SEG": "segredo", "CRI": "criptografia", "DAS": "dast"}
SEC_RX = re.compile(r"SEC[-_]([A-Z]{2,5})[-_](\d{3})")

def categoria_semgrep(rule):
    r = rule.lower()
    if re.search(r"sql|inje", r): return "injecao"
    if "xss" in r: return "xss"
    if re.search(r"secret|credential|password|hardcod", r): return "segredo"
    if re.search(r"crypto|md5|sha1|\bdes\b|ecb", r): return "criptografia"
    if re.search(r"log|pii|pessoal", r): return "lgpd"
    return "configuracao"

def norm_cwe(v):
    if isinstance(v, list): v = v[0] if v else ""
    return str(v) if str(v).startswith("CWE-") else (f"CWE-{v}" if v else "")

def load_semgrep(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for r in d.get("results", []):
        ex = r.get("extra", {})
        out.append({"fonte": "semgrep", "regra": r.get("check_id", ""), "cwe": norm_cwe(ex.get("metadata", {}).get("cwe", "")),
                    "sev_ferramenta": SEV_SEMGREP.get(ex.get("severity", ""), "media"), "arquivo": r.get("path", ""),
                    "linha": r.get("start", {}).get("line"), "descricao": ex.get("message", ""),
                    "categoria": categoria_semgrep(r.get("check_id", "")), "sec_id": None, "evidencia": "semgrep json"})
    return out

def load_gitleaks(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    return [{"fonte": "gitleaks", "regra": x.get("RuleID", ""), "cwe": "CWE-798", "sev_ferramenta": "alta",
             "arquivo": x.get("File", ""), "linha": x.get("StartLine"), "descricao": x.get("Description", "segredo detectado"),
             "categoria": "segredo", "sec_id": None, "evidencia": x.get("Fingerprint", "")} for x in d]

def load_deps(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for dep in d.get("dependencies", []):
        for v in dep.get("vulns", []):
            fix = ", ".join(v.get("fix_versions", [])) or "sem correção publicada"
            out.append({"fonte": "deps", "regra": v.get("id", ""), "cwe": "CWE-1104",
                        "sev_ferramenta": SEV_DEP.get(v.get("severity", "").upper(), "media"), "arquivo": dep.get("manifest", ""),
                        "linha": None, "descricao": f"{dep.get('name')} {dep.get('version')} vulnerável ({v.get('id')}); correção: {fix}",
                        "categoria": "dependencia", "sec_id": None, "evidencia": v.get("id", "")})
    return out

def load_zap(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for site in d.get("site", []):
        for a in site.get("alerts", []):
            nome = a.get("name", "")
            cat = "xss" if re.search(r"cross.?site|xss", nome, re.I) else ("injecao" if re.search(r"sql|injection", nome, re.I) else "dast")
            for inst in a.get("instances", [{}]) or [{}]:
                out.append({"fonte": "zap", "regra": a.get("pluginid", ""), "cwe": f"CWE-{a['cweid']}" if a.get("cweid") else "",
                            "sev_ferramenta": SEV_ZAP.get(str(a.get("riskcode", "1")), "media"), "arquivo": inst.get("uri", ""),
                            "linha": None, "descricao": nome, "categoria": cat, "sec_id": None, "evidencia": f"zap {a.get('pluginid')}"})
    return out

def load_abuse(path, catalog):
    root = ET.parse(path).getroot()
    out, ok, falhou, executados = [], 0, 0, set()
    tipos = {c["id"]: c["tipo"] for c in catalog}
    prioridades = {c["id"]: c["prioridade"] for c in catalog}
    for tc in root.iter("testcase"):
        nome = f"{tc.get('classname', '')}::{tc.get('name', '')}"
        m = SEC_RX.search(nome)
        if not m: continue
        sec = f"SEC-{m.group(1)}-{m.group(2)}"
        executados.add(sec)
        falha = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
        if falha is None:
            ok += 1; continue
        falhou += 1
        tipo = tipos.get(sec, PREFIX_TIPO.get(m.group(1), "configuracao"))
        sev = "alta" if prioridades.get(sec, "P2") == "P1" else "media"
        out.append({"fonte": "abuso", "regra": sec, "cwe": "", "sev_ferramenta": sev, "arquivo": tc.get("classname", ""),
                    "linha": None, "descricao": f"Caso de abuso {sec} falhou: a proteção não se sustenta. {falha.get('message', '')}",
                    "categoria": tipo, "sec_id": sec, "evidencia": (falha.text or falha.get("message", ""))[:300]})
    return out, {"ok": ok, "falhou": falhou, "executados": sorted(executados)}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--semgrep"); ap.add_argument("--gitleaks"); ap.add_argument("--deps"); ap.add_argument("--zap")
    ap.add_argument("--abuse-junit"); ap.add_argument("--sbom")
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    a = ap.parse_args()
    fdir = Path(a.feature_dir)
    out_dir = fdir / "evidence" / "seguranca"
    out_dir.mkdir(parents=True, exist_ok=True)
    cat_p = out_dir / "catalogo.json"
    catalog = json.loads(cat_p.read_text(encoding="utf-8"))["casos"] if cat_p.exists() else []
    achados, fontes, casos = [], {}, {"ok": 0, "falhou": 0, "executados": [], "ausentes": []}
    for nome, fn, arg in (("semgrep", load_semgrep, a.semgrep), ("gitleaks", load_gitleaks, a.gitleaks),
                          ("deps", load_deps, a.deps), ("zap", load_zap, a.zap)):
        if arg:
            res = fn(arg); achados += res; fontes[nome] = len(res)
    if a.abuse_junit:
        res, info = load_abuse(a.abuse_junit, catalog)
        achados += res; casos.update(info); fontes["abuso"] = len(res)
        p1 = [c["id"] for c in catalog if c["prioridade"] == "P1"]
        casos["ausentes"] = sorted(set(p1) - set(info["executados"]))
    if a.sbom:
        shutil.copy(a.sbom, out_dir / "sbom.json"); fontes["sbom"] = 1
    data = {"feature": fdir.name, "fontes": fontes, "achados": achados, "casos_abuso": casos}
    (out_dir / "achados-brutos.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(achados)} achados normalizados de {len(fontes)} fonte(s); casos de abuso: {casos['ok']} ok, {casos['falhou']} falharam, {len(casos['ausentes'])} P1 ausentes")

if __name__ == "__main__":
    main()
