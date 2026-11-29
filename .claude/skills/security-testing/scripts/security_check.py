#!/usr/bin/env python3
"""Portão G6 de segurança: confere a evidência, o catálogo, os testes, o registro e a retroalimentação.

Uso: security_check.py --feature-dir docs/specs/<f> --root <raiz> [--tests tests/seguranca] [--today AAAA-MM-DD]
     [--all] [--json] [--max-blocking 5]
Código de saída 1 se houver bloqueante (critica ou alta aberta, caso P1 sem teste ou sem execução, controle sem
caso de abuso, falso positivo sem prova, DAST sem escopo, SBOM ausente, segredo sem rotação, escape sem FAL)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "security-rules.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
SEC_RX = re.compile(r"SEC[-_]([A-Z]{2,5})[-_](\d{3})")
D = {"seg": "Segurança", "dev": "Dev (dono da correção)", "test": "Test implementation (QA)", "dpo": "DPO / privacidade",
     "arq": "Arquiteto / tech lead", "infra": "Infraestrutura", "lider": "Tech lead"}
RUNTIME = {"autorizacao", "autenticacao", "injecao", "xss", "lgpd"}
STRIDE_ABUSE = re.compile(r"Elevation|Tampering|Disclosure|Spoofing|Escalada|Adulteração|Divulgação", re.I)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--tests", default="tests/seguranca")
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    S = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    fdir, root = Path(a.feature_dir), Path(a.root)
    hoje = datetime.strptime(a.today, "%Y-%m-%d").date()
    evid = fdir / "evidence" / "seguranca"
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})

    cat_p, brutos_p = evid / "catalogo.json", evid / "achados-brutos.json"
    if not cat_p.exists():
        add("bloqueante", D["seg"], "catalogo", "Não há catálogo de casos de segurança. Rode sec_catalog.py.", "Sem catálogo a autorização não tem casos de abuso.")
        cat = {"casos": [], "ameacas": []}
    else:
        cat = json.loads(cat_p.read_text(encoding="utf-8"))
    if not brutos_p.exists():
        add("bloqueante", D["seg"], "achados", "Não há resultados de ferramentas nem de casos de abuso. Rode as ferramentas e sec_run.py.", "Sem execução não há análise de segurança.")
        brutos = {"fontes": {}, "achados": [], "casos_abuso": {"ausentes": []}}
    else:
        brutos = json.loads(brutos_p.read_text(encoding="utf-8"))
    casos = {c["id"]: c for c in cat.get("casos", [])}

    # 1. testes implementados para cada caso
    tdir = root / a.tests
    cobertos = set()
    if tdir.exists():
        for f in tdir.rglob("*"):
            if f.is_file():
                cobertos |= {f"SEC-{m.group(1)}-{m.group(2)}" for m in SEC_RX.finditer(f.read_text(encoding="utf-8", errors="ignore"))}
    for sid, c in casos.items():
        if sid not in cobertos:
            sev = "bloqueante" if c["prioridade"] == "P1" else "importante"
            add(sev, D["test"], sid, f"{sid} ({c['descricao'][:70]}) não tem teste em {a.tests}. Qual teste o implementa?", "Caso sem teste é promessa de segurança não verificada.", None, "teste com SEC-xxx no nome ou comentário")

    # 2. casos P1 que não foram executados
    for sid in brutos.get("casos_abuso", {}).get("ausentes", []):
        add("bloqueante", D["test"], sid, f"{sid} é P1 e não foi executado nesta rodada. Por que não rodou?", "Caso P1 não executado não prova a proteção.")

    # 3. ameaças: controle e caso de abuso
    for am in cat.get("ameacas", []):
        if not am.get("controle"):
            add("bloqueante", D["arq"], am["id"], f"{am['id']} não declara controle. Qual controle mitiga a ameaça?", "Ameaça sem controle é risco aceito sem dono.")
        ref = am.get("teste", "")
        if ref not in casos:
            add("bloqueante", D["seg"], am["id"], f"{am['id']} cita {ref or 'nenhum caso'}, que não existe no catálogo.", "Ameaça sem caso de verificação não é tratada.")
        elif STRIDE_ABUSE.search(am.get("ameaca", "")) and casos[ref]["tipo"] in RUNTIME and casos[ref]["esperado"] not in ("nega", "nao-vaza"):
            add("bloqueante", D["seg"], am["id"], f"{am['id']} é de elevação, adulteração ou divulgação, mas o caso {ref} não verifica recusa.", "Controle para ameaça de abuso precisa de caso de abuso que nega.", None, "caso com esperado nega ou nao-vaza")
        if am.get("status", "").lower().startswith("em andamento"):
            add("importante", D["arq"], am["id"], f"{am['id']} está em andamento. Qual o prazo?", "Ameaça sem prazo não fecha.")

    # 4. registro de vulnerabilidades
    reg_p = root / "docs" / "security" / "registro.json"
    reg = json.loads(reg_p.read_text(encoding="utf-8")) if reg_p.exists() else {"vulns": {}, "fals": {}}
    rot_p = root / "docs" / "security" / "rotacao.md"
    rotacao = rot_p.read_text(encoding="utf-8", errors="ignore") if rot_p.exists() else ""
    for fp, v in reg["vulns"].items():
        vid, sev, st = v["id"], v["severidade"], v["status"]
        if st == "falso-positivo":
            prova = v.get("motivo_escalonamento", "")
            if "prova:" not in prova and "prova" not in prova:
                add("bloqueante", D["seg"], vid, f"{vid} foi marcada como falso positivo sem prova.", "Falso positivo sem prova vira vulnerabilidade escondida.")
            continue
        if st == "resolvida-verificada":
            continue
        if v["categoria"] == "segredo" and (fp in rotacao or v["arquivo"] in rotacao):
            add("importante", D["lider"], vid, f"{vid} (segredo) foi rotacionado, mas continua no histórico do git. Avalie reescrita do histórico.", "Rotação é o controle real; o histórico ainda expõe o valor antigo.")
            continue
        if sev in ("critica", "alta"):
            add("bloqueante", D["dev"], vid, f"{vid} [{sev}] está aberta e bloqueia o G6: {v['descricao'][:80]}", "Crítica e alta abertas não entram em produção.", None, f"correção até {v['prazo']}")
        elif sev == "media":
            add("importante", D["dev"], vid, f"{vid} [média] aberta: {v['descricao'][:80]}", "Média tem plano com prazo, não bloqueia.", None, f"prazo {v['prazo']}")
        if v.get("prazo") and datetime.strptime(v["prazo"], "%Y-%m-%d").date() < hoje:
            add("importante", D["lider"], vid, f"{vid} passou do prazo ({v['prazo']}).", "Prazo vencido sem decisão é risco aceito sem dono.")
        if v["categoria"] == "lgpd" and sev in ("critica", "alta", "media"):
            add("importante", D["dpo"], vid, f"{vid} envolve dado pessoal. O DPO foi informado?", "Vazamento de dado pessoal pode exigir comunicação.")

    # 5. retroalimentação: escape sem falha registrada, falha com lacuna
    for fp, v in reg["vulns"].items():
        if v.get("fal") is None and v["status"] == "aberta" and v.get("origem") in S["fases_ordem"] and S["fases_ordem"].index(v["origem"]) < S["fases_ordem"].index(S["fase_deteccao"]):
            add("bloqueante", D["lider"], v["id"], f"{v['id']} escapou de {v['origem']} e não tem falha de retroalimentação.", "Escape sem registro repete a falha na próxima feature.", None, "FAL-NNN e ACAO-NNN")
    fal_dir = root / "docs" / "retro" / "falhas"
    if fal_dir.exists():
        for f in fal_dir.glob("FAL-*.md"):
            t = f.read_text(encoding="utf-8", errors="ignore")
            if "a definir" in t and "tipo: seguranca" in t:
                add("importante", D["dev"], f.stem, f"{f.stem} ainda tem causa raiz ou gap ‘a definir’. A fase de origem precisa completar.", "Falha sem causa e sem gap não gera melhoria.", None, "causa_raiz e gap_do_processo preenchidos")

    # 6. evidências obrigatórias
    if brutos.get("fontes", {}).get("gitleaks") and not rotacao:
        add("bloqueante", D["infra"], "rotacao", "Há segredo detectado e não há registro de rotação em docs/security/rotacao.md.", "Segredo exposto continua válido até ser revogado.", None, "fingerprint, data, responsável, verificação")
    if (fdir / "evidence" / "seguranca").exists() and any(c["tipo"] == "dependencia" for c in cat.get("casos", [])):
        if not (evid / "sbom.json").exists():
            add("bloqueante", D["dev"], "sbom", "Não há SBOM (CycloneDX) do artefato em evidence/seguranca/sbom.json.", "Sem SBOM não se sabe quais componentes e versões estão no artefato.", None, "CycloneDX 1.5 ou superior")
    if brutos.get("fontes", {}).get("zap"):
        esc = evid / "escopo-dast.md"
        t = esc.read_text(encoding="utf-8", errors="ignore") if esc.exists() else ""
        if not t:
            add("bloqueante", D["seg"], "escopo-dast", "O DAST rodou sem escopo registrado (alvo, autorização, ambiente).", "Teste dinâmico sem escopo pode atingir sistema que não é alvo.", None, "evidence/seguranca/escopo-dast.md")
        elif re.search(r"alvo:.*produ[cç][aã]o", t, re.I) or not re.search(r"autoriza", t, re.I):
            add("bloqueante", D["seg"], "escopo-dast", "O escopo do DAST aponta para produção ou não tem autorização.", "DAST só roda em paridade e com autorização registrada.")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    abertas = sum(1 for v in reg["vulns"].values() if v["status"] == "aberta")
    verdict = "G6 NÃO APROVADO (há bloqueantes)" if cnt["bloqueante"] else ("G6 APROVÁVEL COM RESSALVAS" if cnt["importante"] else "G6 OK")
    if a.json:
        print(json.dumps({"casos": len(casos), "vulns_abertas": abertas, "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Portão G6 de segurança — {fdir.name}", f"{len(casos)} casos · {abertas} vulnerabilidades abertas · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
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
                if g["sugestao"]: out.append(f"- Sugestão: {g['sugestao']}")
                if g["formato"]: out.append(f"- Formato: {g['formato']}")
        resto = [g for g in gaps if g not in rodada]
        if resto:
            out.append("\n## Na fila (não tratar agora)")
            out.append(", ".join(f"{g['id']} {g['item']} ({g['prioridade']})" for g in resto))
        print("\n".join(out))
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
