#!/usr/bin/env python3
"""Verificador da documentação de produto e técnica: confere se o que está escrito existe no código e se
as seções obrigatórias estão presentes. Não lê segredos e não avalia prosa.

Uso: docs_check.py --feature-dir docs/specs/<f> --root <raiz> [--today AAAA-MM-DD] [--all] [--json] [--max-blocking 5]
Código de saída 1 se houver bloqueante."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
SECOES_PRODUTO = ["problema", "valor", "o que muda", "como usar", "limitacoes", "flags", "impacto e migracao"]
SECOES_RUNBOOK = ["deploy", "rollback", "flags", "metricas", "alertas", "diagnostico", "dependencias", "contatos"]
ENV_RX = re.compile(r"process\.env\.([A-Z][A-Z0-9_]+)|os\.environ\[['\"]([A-Z][A-Z0-9_]+)['\"]\]|os\.getenv\(['\"]([A-Z][A-Z0-9_]+)['\"]|getenv\(['\"]([A-Z][A-Z0-9_]+)['\"]|GetEnvironmentVariable\(['\"]([A-Z][A-Z0-9_]+)['\"]")
SEGREDO_NOME = re.compile(r"SECRET|TOKEN|PASSWORD|SENHA|KEY|CHAVE|CONN|CREDENCIAL", re.I)
RELATIVA = re.compile(r"\b(ontem|amanhã|amanha|hoje|semana que vem|próxima semana|proxima semana|mês que vem|mes que vem)\b", re.I)
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CODIGO_EXT = {".py", ".ts", ".tsx", ".js", ".jsx", ".cs", ".java", ".go", ".kt", ".rb", ".php"}
IGNORA = {"node_modules", ".git", "bin", "obj", "dist", "build", "docs", "tests", "evidence", "__pycache__", ".venv"}

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()

def secoes(md):
    out = {}
    for p in re.split(r"(?m)^##\s+", md):
        head = p.split("\n", 1)[0]
        if head.strip():
            out[norm(head)] = out.get(norm(head), "") + p
    return out

def codigo_inteiro(root):
    for f in root.rglob("*"):
        if f.is_file() and f.suffix in CODIGO_EXT and not any(part in IGNORA for part in f.relative_to(root).parts):
            yield f

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    fdir, root = Path(a.feature_dir), Path(a.root)
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})
    PO, DEV, SRE, SEG, DPO = "PO / produto", "Dev (autor da mudança)", "SRE / on-call", "Segurança", "DPO / privacidade"

    # 1. resumo de produto
    prod_p = fdir / "product.md"
    prod = prod_p.read_text(encoding="utf-8", errors="ignore") if prod_p.exists() else ""
    if not prod:
        add("bloqueante", PO, "product.md", "Não há resumo de produto da feature. O que muda para o usuário?", "Release sem resumo não é lida por PO, suporte e usuário.", None, "modelo templates/product.md")
    sec = secoes(prod)
    for nome in SECOES_PRODUTO:
        if not any(nome in k for k in sec) or len(re.sub(r"\s", "", next((v for k, v in sec.items() if nome in k), ""))) < 15:
            add("bloqueante", PO, nome, f"A seção ‘{nome}’ do resumo de produto está ausente ou vazia.", "Sem essa seção o resumo não cumpre o papel de release note.")
    flags_txt = next((v for k, v in sec.items() if "flags" in k), "")
    flags = re.findall(r"`([a-z][a-z0-9_]{2,})`", flags_txt)
    codigo_txt = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in codigo_inteiro(root)) if root.exists() else ""
    for fl in flags:
        if fl not in codigo_txt:
            add("bloqueante", DEV, fl, f"O resumo documenta a flag ‘{fl}’, que não existe no código. Ela existe, ou o nome está errado?", "Documentar o que não existe engana o operador e o suporte.", None, "nome exato da flag no código")
    mudanca = next((v for k, v in sec.items() if "o que muda" in k), "")
    for ident in set(re.findall(r"`([A-Za-z_][\w.]{7,})`", mudanca)):
        if ident not in codigo_txt and ident not in prod.replace(ident, ""):
            add("importante", DEV, ident, f"O resumo cita ‘{ident}’, mas não encontrei esse identificador no código.", "Referência a símbolo inexistente ou renomeado.")
    for linha in prod.splitlines():
        if re.search(r"\b(débito|debito)\b", linha, re.I) and not re.search(r"[A-Z]{2,}-\d+", linha):
            add("importante", DEV, "débito", f"Menção a débito sem ticket na mesma linha: ‘{linha.strip()[:60]}’.", "Débito sem ticket não tem dono nem prazo. O ticket deve estar na mesma linha da menção.", None, "TKT-123 ou DEBT-123")

    # 2. changelog na raiz (Keep a Changelog)
    cl_p = root / "CHANGELOG.md"
    cl = cl_p.read_text(encoding="utf-8", errors="ignore") if cl_p.exists() else ""
    if "## [Unreleased]" not in cl:
        add("bloqueante", DEV, "CHANGELOG.md", "O CHANGELOG não tem seção ‘## [Unreleased]’ (Keep a Changelog).", "Sem a seção a próxima release não tem onde registrar a mudança.", None, "## [Unreleased]")
    ticket = fdir.name.split("-")[0] + "-" + fdir.name.split("-")[1] if fdir.name.count("-") >= 1 else fdir.name
    if ticket not in cl and fdir.name not in cl:
        add("bloqueante", DEV, "CHANGELOG.md", f"A feature {fdir.name} não aparece no CHANGELOG.", "Mudança sem entrada no changelog não chega aos consumidores.", None, f"- {ticket}: descrição")

    # 3. runbook quando há flag ou mudança operacional
    if flags:
        rb = root / "docs" / "runbooks"
        arquivos = list(rb.glob("*.md")) if rb.exists() else []
        if not arquivos:
            add("bloqueante", SRE, "runbook", "A feature tem flag, mas não há runbook em docs/runbooks/.", "Operar uma flag sem runbook é tentar desfazer no escuro.", None, "modelo templates/runbook.md")
        else:
            texto_rb = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in arquivos)
            sr = secoes(texto_rb)
            for nome in SECOES_RUNBOOK:
                if not any(nome in k for k in sr):
                    add("bloqueante", SRE, nome, f"O runbook não tem a seção ‘{nome}’.", "Runbook sem essa seção deixa o on-call sem o passo que precisa.")

    # 4. contratos ligados aos OP da spec
    spec_p = fdir / "02-spec.md"
    ops = sorted(set(re.findall(r"\bOP-\d+\b", spec_p.read_text(encoding="utf-8", errors="ignore")))) if spec_p.exists() else []
    if ops:
        cdir = fdir / "contracts"
        arq = [f for f in cdir.rglob("*") if f.is_file()] if cdir.exists() else []
        if not arq:
            add("bloqueante", DEV, "contracts", f"A spec tem {len(ops)} operação(ões), e não há contrato publicado em contracts/.", "Integrador sem contrato adivinha o formato e quebra.", None, "OpenAPI, AsyncAPI ou JSON Schema")
        else:
            texto_c = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in arq)
            for op in ops:
                if op not in texto_c:
                    add("importante", DEV, op, f"{op} está na spec, mas não aparece em contracts/. Qual operationId ou canal o representa?", "Contrato que não cobre a operação da spec diverge do que foi aprovado.")

    # 5. variáveis de ambiente: lidas no código e documentadas
    lidas = set()
    for f in codigo_inteiro(root):
        for m in ENV_RX.finditer(f.read_text(encoding="utf-8", errors="ignore")):
            lidas.add(next(g for g in m.groups() if g))
    doc_env = ""
    for nome in ("README.md", ".env.example", "docs/config.md"):
        p = root / nome
        if p.exists(): doc_env += p.read_text(encoding="utf-8", errors="ignore")
    for v in sorted(lidas):
        if v not in doc_env:
            add("bloqueante", DEV, v, f"A variável ‘{v}’ é lida no código e não está documentada (README, .env.example ou docs/config.md).", "Variável não documentada é configuração que só o autor conhece.", None, "nome, propósito, formato e se é segredo")
    ex = root / ".env.example"
    if ex.exists():
        for linha in ex.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"^\s*([A-Z][A-Z0-9_]+)\s*=\s*(.*)$", linha)
            if m and SEGREDO_NOME.search(m.group(1)) and m.group(2).strip().strip("'\""):
                add("bloqueante", SEG, m.group(1), f"O .env.example traz valor para ‘{m.group(1)}’, que parece segredo. Remova o valor.", "Valor real em exemplo vaza para o repositório.", None, f"{m.group(1)}=")

    # 6. segredos e PII nos documentos
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        for md in list(root.rglob("*.md")):
            if any(p in IGNORA - {"docs"} for p in md.relative_to(root).parts): continue
            for lvl, cat, ln, _ in scan_text(md.read_text(encoding="utf-8", errors="ignore")):
                if lvl == "high":
                    add("bloqueante", DPO if "PII" in cat or "CPF" in cat or "e-mail" in cat.lower() else SEG, f"{md.relative_to(root).as_posix()}:{ln}", f"O documento contém {cat} (linha {ln}). Troque por dado sintético.", "Documentação é publicada; dado real vira vazamento.", None, "example.com ou dado sintético")
    except Exception:
        pass

    # 7. links locais, diagramas, datas relativas
    for md in [prod_p] + list(root.rglob("*.md")):
        if not md.exists() or any(p in IGNORA - {"docs"} for p in md.relative_to(root).parts): continue
        t = md.read_text(encoding="utf-8", errors="ignore")
        for l in LINK.findall(t):
            if l.startswith(("http", "#", "mailto:")): continue
            if not (md.parent / l.split("#")[0]).exists() and not (root / l.split("#")[0]).exists():
                add("bloqueante", DEV, f"{md.name}:{l}", f"O link ‘{l}’ em {md.name} não aponta para arquivo existente.", "Link quebrado é documentação que não leva a lugar nenhum.", None, "caminho relativo válido")
        if re.search(r"```mermaid", t) and len(re.findall(r"```", t)) % 2:
            add("bloqueante", DEV, md.name, f"O diagrama Mermaid em {md.name} não fecha o bloco de código.", "Diagrama sem fechamento não renderiza e esconde o resto do documento.", None, "bloco ```mermaid ... ```")
        for m in RELATIVA.finditer(t):
            add("importante", PO, f"{md.name}:{m.group(0)}", f"‘{m.group(0)}’ depende de quando é lido. Qual a data absoluta?", "Data relativa fica errada na primeira semana depois da publicação.", None, "AAAA-MM-DD")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "DOCUMENTAÇÃO INCONSISTENTE (há bloqueantes)" if cnt["bloqueante"] else ("DOCUMENTAÇÃO COM PENDÊNCIAS" if cnt["importante"] else "DOCUMENTAÇÃO CONSISTENTE")
    if a.json:
        print(json.dumps({"flags": flags, "operacoes": ops, "variaveis_lidas": sorted(lidas), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Documentação — {fdir.name}", f"{len(flags)} flags · {len(ops)} operações · {len(lidas)} variáveis de ambiente · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
        if a.all: rodada, titulo = gaps, "Todos os achados"
        else:
            rodada = [g for g in gaps if g["prioridade"] == "bloqueante"][:a.max_blocking]
            titulo = f"Rodada atual (até {a.max_blocking} bloqueantes)"
            if not rodada:
                rodada = [g for g in gaps if g["prioridade"] == "importante"][:a.max_blocking]
                titulo = f"Rodada atual (sem bloqueantes, até {a.max_blocking} importantes)"
        out.append(f"## {titulo}, por destinatário")
        by = defaultdict(list)
        for g in rodada: by[g["destinatario"]].append(g)
        for dest, items in by.items():
            out.append(f"\n### Para: {dest}")
            for g in items:
                out.append(f"**{g['id']} [{g['prioridade']}] {g['item']}** {g['pergunta']}")
                out.append(f"- Por que importa: {g['por_que']}")
                if g["formato"]: out.append(f"- Formato: {g['formato']}")
        print("\n".join(out))
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
