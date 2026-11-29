#!/usr/bin/env python3
"""Checador do 04-test-scenarios.md: confere se os cenários cobrem a especificação e gera perguntas.

Uso:
  scenarios_check.py docs/specs/<feature>/04-test-scenarios.md
  scenarios_check.py ARQUIVO --spec 02-spec.md --arch 03-architecture.md
  scenarios_check.py ARQUIVO --all | --json | --schema docs/test-schema.json
Código de saída 1 se houver lacuna bloqueante (verificação do portão G3)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "test-deliverable.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
PLACEHOLDER = re.compile(r"^(\?+|tbd|tbc|a definir|n/?a|-|—|…|\.\.\.|todo|<[^>]*>)$", re.I)

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()

def empty(v):
    v = (v or "").strip()
    return not v or bool(PLACEHOLDER.match(v)) or bool(re.fullmatch(r"(<[^>]*>\s*)+", v))

def strip_comments(md): return re.sub(r"<!--.*?-->", "", md, flags=re.S)

def split_h2(md):
    secs, cur, buf = [], None, []
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if cur is not None: secs.append((cur, "\n".join(buf)))
            cur, buf = m.group(1), []
        elif cur is not None:
            buf.append(line)
    if cur is not None: secs.append((cur, "\n".join(buf)))
    return secs

def section(md, words):
    """Concatena todas as seções cujo título casa: título repetido não esconde conteúdo."""
    out = []
    for title, body in split_h2(md):
        n = norm(title)
        if any(w in n for w in words): out.append(body)
    return "\n".join(out)

def table_rows(body):
    rows, header = [], None
    for l in body.splitlines():
        if not l.strip().startswith("|"): continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells): continue
        if header is None:
            header = [norm(c) for c in cells]; continue
        rows.append(cells)
    return header or [], rows

def parse_blocks(body, prefixes):
    blocks, cur, last = [], None, None
    head = re.compile(r"^###\s+((?:%s)-\d+)\s*[·:\-–]?\s*(.*)$" % "|".join(prefixes))
    for line in body.splitlines():
        h = head.match(line)
        if h:
            cur = {"id": h.group(1), "titulo": h.group(2).strip(), "f": {}}
            blocks.append(cur); last = None; continue
        if cur is None: continue
        kv = re.match(r"^\s*-\s*([^:]{2,40}):\s*(.*)$", line)
        if kv:
            last = norm(kv.group(1)).replace(" ", "_").replace("-", "_")
            cur["f"][last] = kv.group(2).strip()
        elif last and re.match(r"^\s{2,}\S", line):
            cur["f"][last] += " " + line.strip()
    return blocks

def ids_in(text):
    return set(re.findall(r"\b(?:RF|RNF|RN|OP|MSG|QAS|CAP|DA)-\d+\b", text))

def main_check(md, spec_md, arch_md, schema):
    md = strip_comments(md)
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})
    D = schema["destinatarios"]

    # Modelo da spec
    spec_md = strip_comments(spec_md or "")
    secs = {k: section(spec_md, words) for k, words in schema["spec_sections"].items()}
    rfs = parse_blocks(secs["comportamentos"], ["RF"])
    ops = parse_blocks(secs["contratos"], ["OP"])
    msgs = parse_blocks(secs["contratos"], ["MSG"])
    spec_ids = {b["id"] for b in rfs + ops + msgs}
    spec_ids |= set(re.findall(r"\b(?:RNF|RN)-\d+\b", spec_md))
    arch_ids = set(re.findall(r"QAS-\d+", strip_comments(arch_md or "")))

    # Cenários
    cens = parse_blocks(md, ["CEN"])
    if not cens:
        add("bloqueante", D["cobertura"], "cenários", "Nenhum cenário CEN-xxx foi encontrado. Qual a primeira leva de cenários a partir da especificação aprovada?", "Sem cenário não há G3.")
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        for lvl, cat, ln, _ in scan_text(md):
            if lvl == "high":
                add("bloqueante", D["pii"], f"documento:linha {ln}", f"Os cenários contêm {cat} na linha {ln}. Use massa sintética (CPF inválido ou harness:allow-synthetic).", "Massa de teste com dado real viola a LGPD e vaza para logs de CI.")
    except Exception:
        pass

    def fv(c, k): return c["f"].get(k, "")
    def origin_ids(c): return ids_in(fv(c, "origem")) | set(re.findall(r"AUT-[\w-]+|ESTADO-[\w-]+", fv(c, "origem")))

    for c in cens:
        cid = c["id"]
        for k in schema["fields_required"]:
            if empty(fv(c, k)):
                add("bloqueante", D["cobertura"], f"{cid}.{k}", f"{cid} não preenche o campo ‘{k}’. Qual é?", "Cenário sem origem, técnica, nível, dado, ação ou resultado não é executável nem rastreável.")
        if fv(c, "nivel") and norm(fv(c, "nivel")) not in schema["levels"]:
            add("importante", D["cobertura"], f"{cid}.nivel", f"{cid} tem nível ‘{fv(c,'nivel')}’, que não existe no modelo.", "Nível fora do modelo quebra a contagem da pirâmide.", None, " | ".join(schema["levels"]))
        if fv(c, "tecnica") and norm(fv(c, "tecnica")) not in schema["techniques"]:
            add("importante", D["cobertura"], f"{cid}.tecnica", f"{cid} usa técnica ‘{fv(c,'tecnica')}’, que não existe no modelo.", "Técnica explícita é o que permite revisar por que o caso existe.", None, " | ".join(schema["techniques"]))
        if fv(c, "categoria") and norm(fv(c, "categoria")) not in schema["categories"]:
            add("importante", D["cobertura"], f"{cid}.categoria", f"{cid} tem categoria ‘{fv(c,'categoria')}’, que não existe no modelo.", "Categoria fora do modelo fica fora da cobertura.", None, " | ".join(schema["categories"]))
        ent = fv(c, "entao")
        if ent and any(v in norm(ent) for v in [norm(x) for x in schema["vague_oracle"]]):
            add("importante", D["oraculo"], f"{cid}.entao", f"O resultado de {cid} é vago. Qual status, valor ou mensagem exata o sistema devolve?", "Oráculo vago faz o teste passar sem provar nada.", None, "valor exato, status ou mensagem")
        elif ent and not re.search(r"\d|‘|'|\"|[A-Z_]{4,}", ent):
            add("importante", D["oraculo"], f"{cid}.entao", f"O resultado de {cid} não tem valor concreto. Qual é o valor esperado?", "Sem valor concreto o oráculo não distingue acerto de falha.", None, "valor com unidade ou identificador")
        if fv(c, "prioridade") and fv(c, "prioridade") not in schema["priorities"]:
            add("importante", D["cobertura"], f"{cid}.prioridade", f"{cid} tem prioridade inválida. Use P1, P2 ou P3.", "A prioridade define a ordem de execução quando o tempo é curto.", None, "P1 | P2 | P3")
        if not origin_ids(c) and not re.search(r"AUT-|ESTADO-", fv(c, "origem")):
            add("bloqueante", D["cobertura"], f"{cid}.origem", f"{cid} não aponta para nenhum item da especificação. A qual RF, OP, MSG, RNF ou QAS ele pertence?", "Cenário sem origem não tem motivo para existir.")
        else:
            unknown = {x for x in origin_ids(c) - spec_ids - arch_ids if not x.startswith(("AUT-", "ESTADO-"))}
            if unknown and spec_md:
                add("bloqueante", D["cobertura"], f"{cid}.origem", f"{cid} cita {', '.join(sorted(unknown))}, que não existe na especificação nem na arquitetura.", "Origem inexistente quebra a rastreabilidade.")

    # Cobertura por item da especificação
    def covering(item_id, pred=lambda c: True):
        return [c for c in cens if item_id in origin_ids(c) and pred(c)]
    neg = set(schema["negative_categories"])
    for rf in rfs:
        if not covering(rf["id"], lambda c: norm(fv(c, "categoria")) == "positivo"):
            add("bloqueante", D["cobertura"], rf["id"], f"{rf['id']} não tem cenário positivo. Qual o caminho feliz a provar?", "RF sem positivo não prova que a funcionalidade existe.", None, "Dado · Quando · Então")
        if not covering(rf["id"], lambda c: norm(fv(c, "categoria")) in neg):
            add("bloqueante", D["cobertura"], rf["id"], f"{rf['id']} não tem cenário negativo. Qual entrada ou condição deve ser recusada?", "RF sem negativo deixa a recusa sem prova.", None, "Dado · Quando · Então")

    for op in ops:
        codes = sorted(set(re.findall(r"\b[A-Z]{2,5}-\d{3}\b", op["f"].get("erros", ""))))
        for code in codes:
            if not covering(op["id"], lambda c, code=code: code in fv(c, "entao")):
                add("bloqueante", D["cobertura"], f"{op['id']}.{code}", f"{op['id']} devolve {code}. Qual cenário prova a condição e o resultado de {code}?", "Erro declarado sem teste é erro que o cliente recebe em produção.", None, "Dado · Quando · Então com o código")
        idem = op["f"].get("idempotencia", "")
        if idem and not empty(idem) and not norm(idem).startswith("nao"):
            if not covering(op["id"], lambda c: norm(fv(c, "tecnica")) == "duplicidade"):
                add("importante", D["cobertura"], f"{op['id']}.idempotencia", f"{op['id']} é idempotente. Qual cenário repete a chamada e prova que o efeito não duplica?", "Idempotência só é provada repetindo a operação.", None, "técnica duplicidade")
        entradas = op["f"].get("entradas", "")
        if re.search(r"\d+\s*(caracteres|itens|dígitos|digitos|dias|horas|minutos|%)|até \d+|máximo|mínimo", entradas, re.I):
            if not covering(op["id"], lambda c: norm(fv(c, "tecnica")) == "valor-limite"):
                add("importante", D["cobertura"], f"{op['id']}.limites", f"{op['id']} tem limites nas entradas. Quais valores estão logo abaixo, no limite e logo acima?", "Erros de fronteira são a fonte mais comum de defeito de entrada.", None, "valor-limite: abaixo, no limite, acima")

    for m in msgs:
        g = m["f"].get("garantia_de_entrega", "")
        if re.search(r"pelo menos uma vez|efetivamente uma vez", g, re.I):
            if not covering(m["id"], lambda c: norm(fv(c, "tecnica")) == "duplicidade"):
                add("bloqueante", D["cobertura"], f"{m['id']}.garantia", f"{m['id']} entrega com repetição possível. Qual cenário envia a mesma mensagem duas vezes e prova o efeito único?", "Consumidor sem teste de repetição duplica efeito em produção.", None, "técnica duplicidade")
        if not empty(m["f"].get("tratamento_de_falha", "")):
            if not covering(m["id"], lambda c: norm(fv(c, "tecnica")) == "falha-dependencia"):
                add("bloqueante", D["cobertura"], f"{m['id']}.falha", f"{m['id']} tem tratamento de falha. Qual cenário força a falha do consumidor e verifica o destino da mensagem?", "Tratamento de falha sem teste não é provado.", None, "técnica falha-dependencia")
        if not empty(m["f"].get("ordenacao", "")) and not norm(m["f"].get("ordenacao", "")).startswith("nao"):
            if not covering(m["id"], lambda c: norm(fv(c, "tecnica")) == "ordem"):
                add("importante", D["cobertura"], f"{m['id']}.ordem", f"{m['id']} tem ordem exigida. Qual cenário entrega fora de ordem?", "Ordem é garantida só se alguém a testa.", None, "técnica ordem")

    # Estados
    transitions = re.findall(r"([A-ZÇÃÕÉÍÁÚ_]{3,})\s*→\s*([A-ZÇÃÕÉÍÁÚ_]{3,})", secs["estados"])
    for a, b in transitions:
        if not any(norm(fv(c, "tecnica")) == "transicao-estado" and a.lower() in norm(c["f"].get("dado", "") + c["f"].get("quando", "")) and b.lower() in norm(fv(c, "entao")) for c in cens):
            add("importante", D["cobertura"], f"transição {a}→{b}", f"A transição {a} → {b} não tem cenário. Qual ação a provoca e qual resultado se espera?", "Transição sem teste pode mudar sem aviso.", None, "técnica transicao-estado")
    if transitions and not any(norm(fv(c, "tecnica")) == "transicao-estado" and norm(fv(c, "categoria")) == "negativo" for c in cens):
        add("importante", D["cobertura"], "estados", "Nenhuma transição inválida é provada. Qual transição não pode acontecer e o que o sistema responde?", "Máquina de estados testada só no caminho válido aceita transições proibidas.", None, "transição proibida → recusa")

    # Autorização
    header, rows = table_rows(secs["autorizacao"])
    for r in rows:
        role = r[0] if r else ""
        if not role or empty(role): continue
        if not any(norm(role) in norm(fv(c, "dado") + " " + fv(c, "quando") + " " + fv(c, "entao") + " " + fv(c, "origem")) and norm(fv(c, "categoria")) in ("autorizacao", "seguranca") for c in cens):
            add("bloqueante", D["autorizacao"], f"AUT-{role}", f"O papel ‘{role}’ não tem cenário de autorização. Qual ação ele tenta, e qual resposta é esperada?", "Matriz de autorização sem teste é regra que ninguém verificou.", None, "Dado · Quando · Então com o papel")

    # LGPD por classe de dado
    dh, drows = table_rows(secs["dados"])
    if dh:
        ci = next((i for i, h in enumerate(dh) if "classe" in h), None)
        for r in drows:
            if ci is None or ci >= len(r): continue
            campo, classe = r[0], norm(r[ci])
            if not campo or empty(campo): continue
            if any(k in classe for k in schema["sensitive_classes"] + schema["personal_classes"]):
                if not any(norm(campo) in norm(fv(c, "dado") + " " + fv(c, "quando") + " " + fv(c, "entao")) and norm(fv(c, "categoria")) == "lgpd" for c in cens):
                    sens = any(k in classe for k in schema["sensitive_classes"])
                    add("bloqueante" if sens else "importante", D["lgpd"], f"LGPD.{campo}", f"O campo ‘{campo}’ é de classe {r[ci]}. Qual cenário prova o mascaramento, a retenção ou o acesso restrito?", "Dado pessoal sem cenário de LGPD só é descoberto na auditoria.", None, "categoria lgpd")

    # NFR (SLO e QAS)
    for rid in sorted(set(re.findall(r"RNF-\d+", secs["slo"]))):
        if not covering(rid, lambda c: norm(fv(c, "nivel")) == "performance" or norm(fv(c, "tecnica")) == "carga"):
            add("bloqueante", D["nfr"], rid, f"{rid} tem SLO. Qual cenário de carga ou de pico prova a meta?", "Meta sem teste de carga não é verificada antes da produção.", None, "nível performance, técnica carga")
    for qid in sorted(arch_ids):
        if not any(qid in origin_ids(c) for c in cens):
            add("bloqueante", D["nfr"], qid, f"{qid} está na arquitetura, mas não tem cenário. Qual cenário mede a resposta do QAS?", "Cenário de qualidade sem teste não é verificado.")

    # Pirâmide
    if cens:
        e2e = sum(1 for c in cens if norm(fv(c, "nivel")) == "e2e")
        share = e2e / len(cens)
        if share > schema["pyramid_max_e2e_share"]:
            add("importante", D["cobertura"], "pirâmide", f"{e2e} de {len(cens)} cenários são e2e ({share:.0%}). Quais podem descer para integração ou unitário?", "Muito e2e torna a suíte lenta e frágil. Cada e2e precisa justificar a jornada.", None, "e2e só para jornada crítica")
    if not any(norm(fv(c, "nivel")) == "exploratorio" for c in cens) and cens:
        add("desejável", D["cobertura"], "exploratório", "Não há sessão exploratória planejada. Quais áreas de risco pedem um charter?", "Roteiro não encontra o que não foi previsto.", None, "charter: missão, área, duração")

    # Propriedades em regras numéricas
    if re.search(r"\d", secs["regras"]) and not any(norm(fv(c, "tecnica")) == "propriedade" for c in cens):
        add("desejável", D["cobertura"], "propriedades", "As regras têm faixas numéricas. Quais invariantes valem para qualquer entrada?", "Propriedades cobrem combinações que exemplos fixos não cobrem.", None, "invariante da regra")
    return cens, rfs, ops, msgs, gaps

def render(gaps, args, cens, rfs, ops, msgs):
    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "G3 NÃO APROVADO (há bloqueantes)" if cnt["bloqueante"] else ("G3 APROVÁVEL (há ressalvas)" if cnt["importante"] else "G3 OK")
    if args.json:
        print(json.dumps({"cenarios": len(cens), "rf": len(rfs), "op": len(ops), "msg": len(msgs), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
        return cnt
    lines = [f"# Lacunas de {args.arquivo}",
             f"{len(cens)} cenários · {len(rfs)} RF · {len(ops)} OP · {len(msgs)} MSG · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes · {cnt['desejável']} desejáveis → **{verdict}**", ""]
    if args.all: rodada, titulo = gaps, "Todas as lacunas"
    else:
        rodada = [g for g in gaps if g["prioridade"] == "bloqueante"][:args.max_blocking]
        titulo = f"Rodada atual (até {args.max_blocking} bloqueantes)"
        if not rodada:
            rodada = [g for g in gaps if g["prioridade"] == "importante"][:args.max_blocking]
            titulo = f"Rodada atual (sem bloqueantes, até {args.max_blocking} importantes)"
    lines.append(f"## {titulo}, por destinatário")
    by = defaultdict(list)
    for g in rodada: by[g["destinatario"]].append(g)
    for dest, items in by.items():
        lines.append(f"\n### Para: {dest}")
        for g in items:
            lines.append(f"**{g['id']} [{g['prioridade']}] {g['item']}** {g['pergunta']}")
            lines.append(f"- Por que importa: {g['por_que']}")
            if g["sugestao"]: lines.append(f"- Sugestão: {g['sugestao']}")
            if g["formato"]: lines.append(f"- Formato da resposta: {g['formato']}")
    resto = [g for g in gaps if g not in rodada]
    if resto:
        lines.append("\n## Na fila (não perguntar agora)")
        lines.append(", ".join(f"{g['id']} {g['item']} ({g['prioridade']})" for g in resto))
    print("\n".join(lines))
    return cnt

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo")
    ap.add_argument("--spec")
    ap.add_argument("--arch")
    ap.add_argument("--schema")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    path = Path(a.arquivo)
    sp = Path(a.schema) if a.schema else (Path("docs/test-schema.json") if Path("docs/test-schema.json").exists() else DEFAULT_SCHEMA)
    schema = json.loads(sp.read_text(encoding="utf-8"))
    spec_p = Path(a.spec) if a.spec else path.parent / "02-spec.md"
    arch_p = Path(a.arch) if a.arch else path.parent / "03-architecture.md"
    spec_md = spec_p.read_text(encoding="utf-8") if spec_p.exists() else ""
    arch_md = arch_p.read_text(encoding="utf-8") if arch_p.exists() else ""
    cens, rfs, ops, msgs, gaps = main_check(path.read_text(encoding="utf-8"), spec_md, arch_md, schema)
    cnt = render(gaps, a, cens, rfs, ops, msgs)
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
