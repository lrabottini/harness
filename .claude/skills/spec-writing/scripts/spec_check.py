#!/usr/bin/env python3
"""Checador do 02-spec.md. Gera as perguntas certas a partir do modelo canônico da especificação.

Uso:
  spec_check.py docs/specs/<feature>/02-spec.md            # rodada atual (até 5 bloqueantes)
  spec_check.py ARQUIVO --all                               # todas as lacunas
  spec_check.py ARQUIVO --json                              # saída para automação
  spec_check.py ARQUIVO --requirements 01-requirements.md   # confere metas de RNF
  spec_check.py ARQUIVO --schema docs/spec-schema.json      # modelo próprio da empresa
Código de saída 1 se houver lacuna bloqueante (verificação do portão G1)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "spec-deliverable.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
PLACEHOLDER = re.compile(r"^(\?+|tbd|tbc|a definir|a confirmar|n/?a|-|—|…|\.\.\.|todo|<[^>]*>)$", re.I)

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()

def empty(v):
    v = (v or "").strip()
    return not v or bool(PLACEHOLDER.match(v)) or bool(re.fullmatch(r"(<[^>]*>\s*)+", v))

def strip_comments(md): return re.sub(r"<!--.*?-->", "", md, flags=re.S)
def strip_fences(md): return re.sub(r"```.*?```", "", md, flags=re.S)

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

def section_map(md, schema):
    out = {}
    for title, body in split_h2(md):
        n = norm(title)
        for s in schema["sections"]:
            if any(k in n for k in s["match"]):
                out[s["key"]] = out.get(s["key"], "") + "\n" + body
    return out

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

def find_terms(text, terms):
    t = norm(text); hits = []
    for term in terms:
        if re.search(r"(?<![a-z0-9])" + re.escape(norm(term)) + r"(?![a-z0-9])", t):
            hits.append(term)
    return hits

def build(md, schema, reqs_rnf, spec_dir):
    md_c = strip_comments(md)
    secs = section_map(md_c, schema)
    gaps = []

    def add(p, d, item, q, why, sugestao=None, formato=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sugestao, "formato": formato})

    # 0. PII no próprio documento
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        for lvl, cat, ln, _ in scan_text(md_c):
            if lvl == "high":
                add("bloqueante", "DPO / privacidade", f"documento:linha {ln}", f"A especificação contém {cat} na linha {ln}. Troque por dado sintético ou pseudônimo.", "Exemplos e regras não podem carregar dado pessoal real.")
    except Exception:
        pass

    # 1. Seções obrigatórias
    for s in schema["sections"]:
        body = secs.get(s["key"], "")
        if len(re.sub(r"\s", "", body)) < 10:
            add(s["p"], s["d"], s["key"], s["q"], s["why"])

    # 2. Tecnologia fora de restrição (RC)
    for key, body in secs.items():
        for n, line in enumerate(strip_fences(body).splitlines(), 1):
            if "RC-" in line or not line.strip():
                continue
            hit = next((rx for rx in schema["tech_terms"] if re.search(rx, line, re.I)), None)
            if hit:
                word = re.search(hit, line, re.I).group(0)
                add("bloqueante", "Arquiteto / tech lead", f"{key}:linha {n}", f"A linha cita ‘{word}’. Se é restrição imposta, registre como RC-xxx com origem; se não é, descreva o comportamento sem tecnologia.", "A escolha de tecnologia é da arquitetura.", None, "RC-xxx com origem | reescrever sem tecnologia")

    # 3. Linguagem normativa e termos vagos
    for key in ("comportamentos", "regras", "criterios"):
        for n, line in enumerate(secs.get(key, "").splitlines(), 1):
            if re.search(r"\bdeve\b", line):
                add("importante", "PO / solicitante", f"{key}:linha {n}", "Use DEVE em maiúsculas para obrigatório, DEVERIA para recomendado ou PODE para opcional nesta frase.", "Linguagem normativa elimina a dúvida sobre o que é obrigatório (RFC 2119).", None, "DEVE | DEVERIA | PODE")
            vg = find_terms(line, schema["vague"])
            if vg:
                add("importante", "PO / solicitante", f"{key}:linha {n}", f"Os termos {', '.join('‘'+v+'’' for v in vg[:4])} não são verificáveis. Qual valor ou comportamento exato cada um deve ter?", "Termo vago gera implementações e testes diferentes.")

    # 4. RF: campos e critério de aceite com valores
    rfs = parse_blocks(secs.get("comportamentos", ""), ["RF"])
    if not rfs:
        add("bloqueante", "PO / solicitante", "comportamentos", "Nenhum RF foi descrito. Quais requisitos confirmados esta especificação cobre?", "Sem RF não há o que implementar.")
    for b in rfs:
        check_fields(b, schema["blocks"]["RF"]["fields"], add)

    crit = secs.get("criterios", "").splitlines()
    for b in rfs:
        idx = [i for i, l in enumerate(crit) if b["id"] in l]
        # janela = o próprio item: a linha do ID e as continuações até o próximo marcador ou linha vazia
        def item(i):
            out = [crit[i]]
            for j in range(i + 1, len(crit)):
                if not crit[j].strip() or crit[j].lstrip().startswith(("- ", "* ")): break
                out.append(crit[j])
            return " ".join(out)
        window = norm(" ".join(item(i) for i in idx))
        if not idx or not all(w in window for w in ("dado", "quando", "entao")):
            add("bloqueante", "PO / solicitante", f"{b['id']}.criterio", f"Escreva o critério de aceite de {b['id']} em Dado/Quando/Então, com valores reais.", "O critério vira o cenário de teste; sem valor concreto o teste não tem resultado esperado.", None, "Dado … Quando … Então … (com valores)")

    # 5. Operações e mensagens
    contratos = secs.get("contratos", "")
    ops = parse_blocks(contratos, ["OP"])
    msgs = parse_blocks(contratos, ["MSG"])
    if not ops and not msgs:
        add("importante", "PO / solicitante", "contratos", "Nenhuma operação ou mensagem foi descrita. A funcionalidade não expõe interface? Se sim, registre a justificativa na seção.", "Interface não declarada é contrato implícito, o que gera integração quebrada.")
    for b in ops:
        check_fields(b, schema["blocks"]["OP"]["fields"], add)
        check_erros(b, add)
    for b in msgs:
        check_fields(b, schema["blocks"]["MSG"]["fields"], add)

    # 6. Modelo de dados: classe obrigatória em cada campo
    rows = [l for l in secs.get("dados", "").splitlines() if l.strip().startswith("|")]
    header = None
    for l in rows:
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells):
            continue
        if header is None:
            header = [norm(c) for c in cells]; continue
        row = dict(zip(header, cells))
        campo = cells[0] if cells else "(sem nome)"
        if not campo or empty(campo):
            continue
        classe = norm(row.get("classe", "") if "classe" in row else " ".join(cells))
        if not any(c in classe for c in schema["classes"]):
            add("bloqueante", "DPO / privacidade", f"dados:{campo}", f"Qual a classe de dado de ‘{campo}’ (pessoal, sensível, menor, financeiro ou público)?", "A classe define controles, base legal e retenção antes da arquitetura.", None, "pessoal | sensível | menor | financeiro | público")

    # 7. Metas de RNF (SLI e SLO numéricos) conferidas com a análise de requisitos
    slo = secs.get("slo", "")
    for rid in sorted(set(reqs_rnf) | set(re.findall(r"RNF-\d+", slo))):
        lines = [l for l in slo.splitlines() if rid in l]
        if not lines or not any(re.search(r"\d", re.sub(re.escape(rid), "", l)) for l in lines):
            add("bloqueante", "PO / solicitante", rid, f"{rid} não tem SLI e SLO numéricos na seção de metas. Qual o valor, a janela e a condição de medição?", "Meta sem número não vira teste nem critério para a arquitetura.", None, "SLI | SLO | janela | condição")

    # 8. Decisões deixadas à arquitetura
    for l in secs.get("decisoes", "").splitlines():
        m = re.search(r"\bDA-\d+\b", l)
        if not m: continue
        da = m.group(0)
        if not re.search(r"RNF-\d+|sem RNF", l, re.I):
            add("importante", "Arquiteto / tech lead", da, f"{da} não está ligada a nenhum RNF. Qual meta ela precisa atender, ou é só decisão de implementação?", "Decisão sem RNF não tem critério para escolher a melhor opção.")
        if not re.search(r"pendente|decidido", l, re.I):
            add("importante", "Arquiteto / tech lead", da, f"Qual o status de {da}? Use pendente ou decidido.", "Status é o que o handoff para a arquitetura verifica.", None, "pendente | decidido")

    # 9. Rastreabilidade de tudo que foi especificado
    rast = secs.get("rastreabilidade", "")
    for b in rfs + ops + msgs:
        if b["id"] not in rast:
            add("importante", "PO / solicitante", b["id"], f"{b['id']} não aparece na rastreabilidade. A quais regras e cenários de teste ele se liga?", "Sem rastreio a mudança não tem teste associado.")

    # 10. Modo delta exige as três listas
    m = re.search(r"Modo:\**\s*(\w+)", md_c, re.I)
    if m and norm(m.group(1)) == "delta":
        for w in ("adicionado", "modificado", "removido"):
            if w not in norm(md_c):
                add("importante", "PO / solicitante", "modo delta", f"Na especificação delta falta a lista ‘{w}’. Quais itens foram {w}s?", "No modo delta as três listas mostram exatamente o que muda.", None, "lista de itens")
    return rfs, ops, msgs, gaps

def check_fields(block, fields, add):
    for field, meta in fields.items():
        if empty(block["f"].get(field)):
            add(meta["p"], meta["d"], f"{block['id']}.{field}", meta["q"].replace("{id}", block["id"]), meta["why"])

def check_erros(block, add):
    txt = block["f"].get("erros", "")
    if not txt or empty(txt): return
    for item in re.split(r";|\n", txt):
        if item.strip() and not re.search(r"\bquando\b|\bse\b|\bcaso\b|\bem que\b", norm(item)):
            add("importante", "PO / solicitante", f"{block['id']}.erros", f"Em {block['id']}, o erro ‘{item.strip()[:60]}’ não diz em que condição ocorre.", "Erro sem condição não tem teste de falha.", None, "erro: condição")
            return

def render(gaps, args, rfs, ops, msgs):
    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "G1 NÃO APROVADO (há bloqueantes)" if cnt["bloqueante"] else ("G1 APROVÁVEL (há ressalvas)" if cnt["importante"] else "G1 OK")
    if args.json:
        print(json.dumps({"rf": len(rfs), "op": len(ops), "msg": len(msgs), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
        return cnt
    lines = [f"# Lacunas de {args.arquivo}",
             f"{len(rfs)} RF · {len(ops)} OP · {len(msgs)} MSG · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes · {cnt['desejável']} desejáveis → **{verdict}**", ""]
    if args.all:
        rodada, titulo = gaps, "Todas as lacunas"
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
            if g["sugestao"]: lines.append(f"- Sugestão de resposta: {g['sugestao']}")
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
    ap.add_argument("--schema")
    ap.add_argument("--requirements")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    path = Path(a.arquivo)
    sp = Path(a.schema) if a.schema else (Path("docs/spec-schema.json") if Path("docs/spec-schema.json").exists() else DEFAULT_SCHEMA)
    schema = json.loads(sp.read_text(encoding="utf-8"))
    req_path = Path(a.requirements) if a.requirements else path.parent / "01-requirements.md"
    rnfs = []
    if req_path.exists():
        rnfs = sorted(set(re.findall(r"^###\s+(RNF-\d+)", req_path.read_text(encoding="utf-8"), re.M)))
    rfs, ops, msgs, gaps = build(path.read_text(encoding="utf-8"), schema, rnfs, path.parent)
    cnt = render(gaps, a, rfs, ops, msgs)
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
