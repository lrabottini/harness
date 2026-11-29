#!/usr/bin/env python3
"""Gera o catálogo de casos de segurança a partir da especificação e do modelo de ameaças.

Uso: sec_catalog.py --feature-dir docs/specs/<feature> [--schema schema/security-rules.json]
Saídas (em evidence/seguranca/):
  catalogo.json  casos SEC-xxx, com tipo, origem na spec, resultado esperado e mapeamentos (WSTG, ASVS, ATT&CK, CWE)
  catalogo.md    o mesmo catálogo em tabela, entregue à test-implementation para automação
Fontes: matriz de autorização (02 seção 10), operações (02 seção 5), classes de dado (02 seção 6) e
ameaças (05, linhas AMEA-xxx). Cada caso deve virar teste com o mesmo SEC-xxx no nome ou comentário."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "security-rules.json"

def section(md, words):
    """Concatena todas as seções cujo título casa: título repetido não esconde conteúdo."""
    import unicodedata
    def n(s): return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    out = []
    for p in re.split(r"(?m)^##\s+", md):
        head = p.split("\n", 1)[0]
        if any(w in n(head) for w in words): out.append(p)
    return "\n".join(out)

def table(body):
    rows, header = [], None
    for l in body.splitlines():
        if not l.strip().startswith("|"): continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells): continue
        if header is None:
            header = cells; continue
        rows.append(dict(zip(header, cells)))
    return header or [], rows

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    a = ap.parse_args()
    S = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    fdir = Path(a.feature_dir)
    spec = (fdir / "02-spec.md").read_text(encoding="utf-8") if (fdir / "02-spec.md").exists() else ""
    sec = (fdir / "05-security.md").read_text(encoding="utf-8") if (fdir / "05-security.md").exists() else ""
    casos = []
    def add(tipo, origem, descricao, esperado, extra=None):
        m = S["tipos"][tipo]
        casos.append({"id": None, "tipo": tipo, "origem": origem, "descricao": descricao, "esperado": esperado,
                      "wstg": m["wstg"], "asvs": m["asvs"], "attck": m["attck"], "cwe": m["cwe"], "prioridade": m["prioridade"],
                      "extra": extra or {}})

    # 1. matriz de autorização: cada papel × ação
    _, rows = table(section(spec, ["autorizacao"]))
    for r in rows:
        papel = r.get(list(r.keys())[0], "")
        for acao, valor in list(r.items())[1:]:
            if not papel or not acao: continue
            v = valor.lower()
            if v.startswith("sim"):
                add("autorizacao", f"AUT-{papel}", f"{papel} executa ‘{acao}’: deve ser permitido e registrado", "permite")
            elif v.startswith("não") or v.startswith("nao"):
                add("autorizacao", f"AUT-{papel}", f"{papel} tenta ‘{acao}’ sem permissão: deve negar sem revelar existência", "nega")
    # 2. operações: autenticação e entradas
    ops = re.findall(r"###\s+(OP-\d+)[^\n]*\n(.*?)(?=\n###\s|\n##\s|\Z)", section(spec, ["contratos"]), re.S)
    for op_id, body in ops:
        if re.search(r"autenticacao:\s*\S", body):
            add("autenticacao", op_id, f"{op_id} sem credencial ou com token adulterado/expirado: deve recusar", "nega")
        if re.search(r"entradas:\s*\S", body):
            add("injecao", op_id, f"{op_id} com payload de injeção nas entradas (SQL, comando, caracteres de controle): deve tratar sem executar", "nega")
            add("xss", op_id, f"{op_id} com marcação de script nas entradas refletidas em resposta ou tela: deve codificar", "nao-vaza")
    # 3. classes de dado: campo pessoal ou sensível não pode aparecer em log
    header, drows = table(section(spec, ["modelo de dados"]))
    if header:
        ci = next((i for i, h in enumerate(header) if "classe" in h.lower()), None)
        for r in drows:
            campo = list(r.values())[0]
            classe = (list(r.values())[ci] if ci is not None and ci < len(r) else "").lower()
            if campo and any(k in classe for k in ("pessoal", "sensível", "sensivel", "menor")):
                add("lgpd", f"DADO-{campo}", f"O campo {campo} não aparece em log, erro ou resposta indevida", "nao-vaza")
    # 4. modelo de ameaças: cada AMEA aponta para um caso já existente (não cria caso novo)
    _, amea = table(section(sec, ["ameaca", "ameaças", "modelo"]))
    ameacas = []
    for r in amea:
        aid = list(r.values())[0] if r else ""
        if aid.startswith("AMEA"):
            ameacas.append({"id": aid, "componente": r.get("Componente", ""), "ameaca": r.get("Ameaça (STRIDE/LINDDUN)", ""),
                            "controle": r.get("Controle", ""), "teste": r.get("Teste (SEC)", ""), "status": r.get("Status", "")})
    # 5. obrigações de cadeia de suprimentos e varredura
    add("dependencia", "CADEIA", "SBOM (CycloneDX) gerado para o artefato e dependências versionadas", "presente", {"artefato": "sbom"})
    add("segredo", "SEGREDOS", "Varredura de segredos no histórico do diff e no repositório: nenhum achado sem rotação", "presente")

    # ids estáveis por prefixo explícito, na ordem de geração
    PREFIX = {"autorizacao": "AUT", "autenticacao": "AUTH", "injecao": "INJ", "xss": "XSS", "lgpd": "LGP", "configuracao": "CFG",
              "dependencia": "DEP", "segredo": "SEG", "criptografia": "CRI", "dast": "DAS"}
    contador = {}
    for c in casos:
        p = PREFIX[c["tipo"]]
        contador[p] = contador.get(p, 0) + 1
        c["id"] = f"SEC-{p}-{contador[p]:03d}"
    out = fdir / "evidence" / "seguranca"
    out.mkdir(parents=True, exist_ok=True)
    (out / "catalogo.json").write_text(json.dumps({"feature": fdir.name, "casos": casos, "ameacas": ameacas}, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# Catálogo de segurança — {fdir.name}",
             "Cada caso vira teste automatizado com o SEC-xxx no nome ou em comentário, em tests/seguranca/.",
             "Esperado: `nega` = o sistema deve recusar; `permite` = deve funcionar; `nao-vaza` = não expõe o dado; `presente` = controle ou evidência existe.", "",
             "| ID | Origem | Descrição | Esperado | Prioridade | WSTG | ASVS | ATT&CK | CWE |", "|---|---|---|---|---|---|---|---|---|"]
    for c in casos:
        lines.append(f"| {c['id']} | {c['origem']} | {c['descricao']} | {c['esperado']} | {c['prioridade']} | {c['wstg']} | {c['asvs']} | {c['attck']} | {c['cwe']} |")
    (out / "catalogo.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(casos)} casos e {len(ameacas)} ameaças em {out}")

if __name__ == "__main__":
    main()
