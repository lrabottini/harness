#!/usr/bin/env python3
"""Gera as perguntas certas a partir do MODELO do entregável (01-requirements.md).

Uso:
  gap_check.py docs/specs/<feature>/01-requirements.md            # rodada atual (até 5 bloqueantes)
  gap_check.py ARQUIVO --all                                       # todas as lacunas
  gap_check.py ARQUIVO --json                                      # saída para automação
  gap_check.py ARQUIVO --schema docs/requirements-schema.json      # modelo próprio da empresa
Código de saída: 1 se houver lacuna bloqueante (serve como verificação do portão G0)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "deliverable.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
PLACEHOLDER = re.compile(r"^(\?+|tbd|tbc|a definir|a confirmar|n/?a|-|—|…|\.\.\.|todo|<[^>]*>)$", re.I)

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()

def empty(v):
    v = (v or "").strip()
    return not v or bool(PLACEHOLDER.match(v)) or bool(re.fullmatch(r"(<[^>]*>\s*)+", v))

def strip_comments(md):
    return re.sub(r"<!--.*?-->", "", md, flags=re.S)

def split_sections(md):
    secs, cur, buf = {}, None, []
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if cur is not None: secs[cur] = secs.get(cur, "") + "\n" + "\n".join(buf)
            cur, buf = norm(m.group(1)), []
        elif cur is not None:
            buf.append(line)
    if cur is not None: secs[cur] = secs.get(cur, "") + "\n" + "\n".join(buf)
    return secs

# Moldes EARS (Easy Approach to Requirements Syntax), em português. O RF precisa de um deles e do verbo "deve".
EARS_RX = [re.compile(r"^(quando|enquanto|onde)\b.+\bdeve(m)?\b"),
           re.compile(r"^se\b.+\bentao\b.+\bdeve(m)?\b"),
           re.compile(r"^(o|a|os|as)\s+\S+.*\bdeve(m)?\b")]

def ears_ok(descricao):
    n = norm(descricao)
    return any(rx.search(n) for rx in EARS_RX)

def get_sec(secs, name):
    n = norm(name)
    for k, v in secs.items():
        if k == n or k.startswith(n): return v
    return ""

def parse_table(body):
    rows = [l.strip() for l in body.splitlines() if l.strip().startswith("|")]
    if len(rows) < 2: return []
    cells = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
    head = [norm(c) for c in cells(rows[0])]
    out = []
    for r in rows[1:]:
        c = cells(r)
        if all(re.fullmatch(r":?-{2,}:?", x) or not x for x in c): continue
        if all(empty(x) for x in c): continue
        out.append(dict(zip(head, c)))
    return out

def parse_reqs(body):
    reqs, cur, last = [], None, None
    for line in body.splitlines():
        h = re.match(r"^###\s+([A-Za-z]{2,3}-\d+)\s*[·:\-–]?\s*(.*)$", line)
        if h:
            cur = {"id": h.group(1).upper(), "titulo": h.group(2).strip(), "f": {}}
            reqs.append(cur); last = None; continue
        if cur is None: continue
        kv = re.match(r"^\s*-\s*([A-Za-zÀ-ÿ_]+)\s*:\s*(.*)$", line)
        if kv:
            last = norm(kv.group(1)).replace(" ", "_")
            cur["f"][last] = kv.group(2).strip()
        elif last and re.match(r"^\s{2,}\S", line):
            cur["f"][last] += " " + line.strip()
    return reqs

def find_terms(text, terms):
    t, hits = norm(text), []
    for term in terms:
        nt = norm(term)
        if re.search(r"(?<![a-z0-9])" + re.escape(nt) + r"(?![a-z0-9])", t): hits.append(term)
    return hits

def build_gaps(md, schema):
    md = strip_comments(md)
    secs = split_sections(md)
    stake = parse_table(get_sec(secs, "Partes interessadas"))
    fontes = parse_table(get_sec(secs, "Fontes"))
    src_type = {}
    gaps = []

    def refine(dest):
        for key in schema["dest_keys"].get(dest, []):
            for r in stake:
                if key in norm(r.get("responde por", "") + " " + r.get("papel", "")) and not empty(r.get("papel", "")):
                    return f'{r["papel"]} ({dest})'
        return dest

    def add(p, dest, item, q, why, default=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": refine(dest), "item": item, "pergunta": q, "por_que": why, "sugestao": default, "formato": fmt})

    def fill(t, rid, title): return t.replace("{id}", rid).replace("{titulo}", title or rid)

    # PII/segredo no próprio documento
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        for lvl, cat, ln, snip in scan_text(md):
            if lvl == "high":
                add("bloqueante", "DPO / privacidade", f"documento:linha {ln}", f"O documento contém {cat} na linha {ln}. Posso trocar por pseudônimo (ex.: ‘cliente A’)? Confirme que o dado original não deve ser mantido.", "Fontes como tickets e transcrições costumam trazer dados pessoais. O entregável não pode carregá-los.")
    except Exception:
        pass

    # Seções
    for s in schema["sections"]:
        body = get_sec(secs, s["name"]); txt = re.sub(r"\s+", " ", body).strip()
        if s["kind"] == "table":
            ok = len(parse_table(body)) >= s.get("min_rows", 1)
        elif s["kind"] == "escopo":
            found = {norm(m.group(1)): re.sub(r"[*_`]", "", m.group(2)).strip() for m in re.finditer(r"(?im)^[\s*_`>-]*(dentro|fora|futuro)[*_`]*[ \t]*:[*_`]*[ \t]*(.*)$", body)}
            for k, q in s["qs"].items():
                if empty(found.get(k, "")): add(s["p"], s["d"], f"Escopo ({k})", q, s["why"])
            continue
        else:
            ok = len(txt) >= s.get("min_chars", 10) and not empty(txt)
        if not ok: add(s["p"], s["d"], s["name"], s["q"], s["why"])

    # Fontes
    valid = set(schema["source_types"])
    if not fontes: add("bloqueante", "PO / solicitante", "Fontes", "De onde vêm estes requisitos? Informe tickets, gravações ou transcrições, documentos ou o código a analisar.", "Sem fonte registrada não há rastreabilidade.")
    for r in fontes:
        sid = (r.get("id") or "").upper(); tp = norm(r.get("tipo", ""))
        src_type[sid] = tp
        if tp not in valid: add("bloqueante", "PO / solicitante", sid or "Fontes", f"A fonte {sid or '(sem ID)'} tem tipo ‘{r.get('tipo','')}’. Qual o tipo (codigo, itsm, video, voz, documento, conversa)?", "O tipo define como as evidências são lidas e quão confiáveis são.")
        if empty(r.get("referencia", "")): add("bloqueante", "PO / solicitante", sid or "Fontes", f"Qual a referência da fonte {sid} (ID do ticket, arquivo da transcrição, caminho no repositório)?", "Sem referência ninguém reabre a evidência.")

    # Requisitos
    reqs = parse_reqs(get_sec(secs, "Requisitos"))
    if not reqs:
        add("bloqueante", "PO / solicitante", "Requisitos", "Ainda não há requisitos no formato padrão. Vou extraí-los das fontes registradas.", "Sem requisitos no formato padrão não há G0.")
    seen = {}
    lex = schema["lexicon"]; nfr_seen = set()
    for r in reqs:
        rid, title, F = r["id"], r["titulo"], r["f"]
        prefix = rid.split("-")[0]
        spec = schema["types"].get(prefix)
        if not spec:
            add("importante", "PO / solicitante", rid, f"O tipo de {rid} não é reconhecido (use RF, RNF, RN ou RC). Qual é?", "Cada tipo tem campos obrigatórios próprios."); continue
        must = norm(F.get("prioridade", "")).startswith("must")
        for grp in ("required", "recommended"):
            for fld, m in spec.get(grp, {}).items():
                if empty(F.get(fld)):
                    dflt = None
                    if fld == "criterio_aceite" and all(not empty(F.get(k)) for k in ("ator", "gatilho", "resultado")):
                        dflt = f'Dado que {F["ator"]} está apto, Quando {F["gatilho"]}, Então {F["resultado"]} (rascunho, confirme com valores reais).'
                    add(m["p"], m["d"], f"{rid}.{fld}", fill(m["q"], rid, title), m["why"], dflt, m.get("fmt"))
        # Origem inválida
        refs = re.findall(r"SRC-\d+", (F.get("origem") or "").upper())
        for ref in refs:
            if ref not in src_type: add("bloqueante", "PO / solicitante", f"{rid}.origem", f"{rid} cita {ref}, que não está registrada em Fontes. Qual é essa fonte?", "Referência quebrada impede a rastreabilidade.")
        otypes = {src_type.get(x, "") for x in refs}
        conf = norm(F.get("confianca", "")).replace("hipotese", "hipotese")
        if conf in ("inferido", "hipotese") or (conf and conf not in ("confirmado",) ):
            if "codigo" in otypes:
                add("bloqueante" if (must or prefix in ("RN", "RC")) else "importante", "Dono da regra de negócio", f"{rid}.confianca", f"O código faz isto em {rid}: ‘{F.get('descricao','')[:110]}’. Esse comportamento é intencional e deve ser mantido, ou é defeito?", "O código mostra o que o sistema faz, não o que deveria fazer. Sem confirmação posso eternizar um bug.", None, "intencional | defeito | mudar para …")
            elif conf == "hipotese":
                add("bloqueante" if must else "importante", "PO / solicitante", f"{rid}.confianca", f"{rid} é hipótese minha: ‘{F.get('descricao','')[:110]}’. Confirma, corrige ou descarta?", "Hipótese de requisito Must não pode seguir para a especificação.")
            else:
                add("importante", "PO / solicitante", f"{rid}.confianca", f"{rid} foi deduzido da fonte {', '.join(refs) or '(sem fonte)'}. Quem pode confirmar que está correto?", "Requisito inferido vira confirmado quando um responsável valida por escrito.")
        # Fonte só de voz/vídeo com números
        if otypes and otypes <= {"voz", "video"}:
            blob = " ".join(F.get(k, "") for k in ("descricao", "metrica", "regra", "criterio_aceite"))
            if re.search(r"\d", blob):
                add("importante", "PO / solicitante", f"{rid}.valores", f"Os valores de {rid} vieram só de gravação. Confirme por escrito números, datas, siglas e negações citados (transcrição erra justamente aí).", "Valores ouvidos e não confirmados são a causa mais comum de regra errada vinda de reunião.")
        # Qualidade da redação
        text = " ".join(F.get(k, "") for k in ("descricao", "resultado", "criterio_aceite", "regra"))
        hits = find_terms(text, lex["vague"])
        if hits:
            add("importante", "PO / solicitante", f"{rid}.redacao", f"Em {rid}, os termos {', '.join('‘'+h+'’' for h in hits[:6])} não são mensuráveis. Qual valor ou comportamento exato cada um deve ter?", "Palavras vagas geram interpretações diferentes entre produto, dev e QA.")
        if prefix in ("RF", "RNF", "RN"):
            sol = find_terms(F.get("descricao", ""), lex["solution"])
            if sol:
                add("importante", "PO / solicitante", f"{rid}.solucao", f"{rid} cita ‘{sol[0]}’. Isso é uma necessidade do negócio ou uma decisão de solução? Se for obrigatória, registro como restrição (RC) com o decisor; se não, reescrevo pelo resultado esperado.", "Requisito que descreve solução tira da arquitetura a liberdade de escolher a melhor.")
        d = F.get("descricao", "")
        if prefix == "RF" and (len(re.findall(r"(?<![a-z])deve(?:m|ra)?(?![a-z])", norm(d))) > 1 or ";" in d or "alem disso" in norm(d)):
            add("importante", "PO / solicitante", f"{rid}.singular", f"{rid} parece conter mais de um requisito. Posso dividi-lo em requisitos separados, cada um com seu critério de aceite?", "Requisito composto não pode ser testado nem priorizado em partes.")
        if prefix == "RF" and d.strip() and not empty(d) and not ears_ok(d):
            add("importante", "PO / solicitante", f"{rid}.ears", f"A descrição de {rid} não segue um molde EARS (‘O sistema deve…’, ‘Quando…, o sistema deve…’, ‘Enquanto…, o sistema deve…’, ‘Se…, então o sistema deve…’, ‘Onde…, o sistema deve…’). Posso reescrevê-la no molde que corresponde ao gatilho?", "EARS separa gatilho de resposta e reduz a ambiguidade; é o formato que ferramentas de spec-driven development, como o Kiro, esperam, e o requisito vira critério de aceite sem reinterpretação.", None, "Quando <gatilho>, o sistema deve <resposta>")
        ca = norm(F.get("criterio_aceite", ""))
        if ca and not empty(F.get("criterio_aceite")) and not (("dado" in ca) and ("quando" in ca) and ("entao" in ca)):
            add("importante", "PO / solicitante", f"{rid}.criterio_formato", f"Reescreva o critério de aceite de {rid} em Dado/Quando/Então com valores concretos.", "O formato estruturado vira cenário de teste sem reinterpretação.", None, "Dado … Quando … Então …")
        if prefix == "RNF":
            met = F.get("metrica", "")
            if not empty(met) and not re.search(r"\d", met):
                add("bloqueante" if must else "importante", "Arquiteto / tech lead", f"{rid}.metrica", f"A métrica de {rid} (‘{met}’) não tem número. Qual o valor-alvo e a unidade?", "Requisito não funcional sem número não é testável.", None, "valor + unidade + condição")
            nfr_seen.add(norm(F.get("categoria", "")))
        # Dados pessoais
        dp = F.get("dados_pessoais", "")
        pii_hits = find_terms(text, lex["pii"])
        if not empty(dp) and norm(dp).startswith("nenhum") and pii_hits:
            add("bloqueante", "DPO / privacidade", f"{rid}.dados_pessoais", f"{rid} menciona {', '.join('‘'+h+'’' for h in pii_hits[:4])}, mas está marcado como ‘nenhum’ dado pessoal. Quais dados pessoais o fluxo trata?", "Dado pessoal omitido no requisito aparece só na auditoria de privacidade.")
        elif not empty(dp) and not norm(dp).startswith("nenhum") and ":" not in dp:
            add("importante", "DPO / privacidade", f"{rid}.dados_pessoais", f"Para cada dado pessoal de {rid}, qual a classe (pessoal, sensível, menor, financeiro) e a finalidade?", "Classe e finalidade definem a base legal e os controles.", None, "campo:classe:finalidade; …")
        key = norm(re.sub(r"\s+", " ", d))
        if key and key in seen: add("importante", "PO / solicitante", f"{rid}.duplicidade", f"{rid} e {seen[key]} têm a mesma descrição. São o mesmo requisito?", "Duplicidade gera testes redundantes e regras divergentes.")
        if key: seen[key] = rid

    # Conflitos entre fontes
    for c in parse_table(get_sec(secs, "Conflitos entre fontes")):
        if norm(c.get("status", "")) not in ("resolvido", "fechado"):
            cid = c.get("id", "CONF")
            add("bloqueante", "Decisor", cid, f"Conflito {cid} sobre ‘{c.get('tema','')}’: {c.get('fonte a','?')} diz ‘{c.get('versao a','?')}’, {c.get('fonte b','?')} diz ‘{c.get('versao b','?')}’. Qual versão vale?", "Conflito de regra de negócio não pode ser resolvido pelo agente.", None, "A | B | outra: …")

    # Análise de bug (spec de bug): só se a seção existir
    bug = get_sec(secs, "Análise de bug")
    if bug.strip():
        for rot, nome in (("comportamento atual", "atual"), ("comportamento esperado", "esperado"), ("comportamento que deve permanecer", "que deve permanecer")):
            m = re.search(rf"(?im)^\s*-?\s*\**{rot}\**\s*:\s*(.*)$", bug)
            if not m or empty(m.group(1)):
                add("bloqueante", "PO / solicitante", f"Análise de bug.{nome}", f"A análise de bug não informa o comportamento {nome}. Qual é?", "Bug sem o comportamento atual, o esperado e o que deve permanecer não tem teste de regressão nem critério de correção: corrige-se o sintoma e quebra-se outra coisa.", None, f"Comportamento {nome}: …")
    # Escopo: uma spec por capacidade
    n_rf = sum(1 for r in reqs if r.get("id", "").startswith("RF-"))
    if n_rf > 25:
        add("desejável", "PO / solicitante", "escopo", f"A demanda tem {n_rf} requisitos funcionais. Vale dividir em specs menores, uma por capacidade (ex.: ‘autenticação’ separada de ‘permissões’)?", "Spec grande demais é difícil de revisar e de aprovar por partes; o Kiro e o Spec Kit recomendam uma spec por capacidade.")

    # Cobertura de qualidades não funcionais
    na = norm(get_sec(secs, "Qualidades não aplicáveis"))
    if reqs:
        for cat in schema["nfr_categories"]:
            k = cat["key"]
            if any(k in x for x in nfr_seen) or k in na: continue
            add(cat["p"], cat["d"], f"RNF.{k}", cat["q"] + " Se não se aplica, diga por quê.", "Qualidade não tratada vira requisito descoberto em produção. Se não se aplica, registre em ‘Qualidades não aplicáveis’.")
    return reqs, gaps

def render(reqs, gaps, args):
    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "G0 NÃO APROVADO (há bloqueantes)" if cnt["bloqueante"] else ("G0 APROVÁVEL (há ressalvas)" if cnt["importante"] else "G0 OK")
    if args.json:
        print(json.dumps({"requisitos": len(reqs), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1)); return cnt
    lines = [f"# Lacunas de {args.arquivo}", f"{len(reqs)} requisitos · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes · {cnt['desejável']} desejáveis → **{verdict}**", ""]
    if args.all: rodada = gaps; titulo = "Todas as lacunas"
    else:
        rodada = [g for g in gaps if g["prioridade"] == "bloqueante"][:args.max_blocking]
        titulo = f"Rodada atual (até {args.max_blocking} bloqueantes)"
        if not rodada: rodada = [g for g in gaps if g["prioridade"] == "importante"][:args.max_blocking]; titulo = f"Rodada atual (sem bloqueantes, até {args.max_blocking} importantes)"
    lines.append(f"## {titulo}, agrupada por destinatário")
    by = defaultdict(list)
    for g in rodada: by[g["destinatario"].split(" (")[0]].append(g)
    for dest, items in by.items():
        lines.append(f"\n### Para: {dest}")
        for g in items:
            papel = re.search(r"\((.+)\)$", g["destinatario"])
            lines.append(f"**{g['id']} [{g['prioridade']}] {g['item']}**" + (f" (como {papel.group(1)})" if papel else "") + f" {g['pergunta']}")
            lines.append(f"- Por que importa: {g['por_que']}")
            if g["sugestao"]: lines.append(f"- Sugestão de resposta padrão: {g['sugestao']}")
            if g["formato"]: lines.append(f"- Formato da resposta: {g['formato']}")
    resto = [g for g in gaps if g not in rodada]
    if resto:
        lines.append("\n## Na fila (não perguntar agora)")
        lines.append(", ".join(f"{g['id']} {g['item']} ({g['prioridade']})" for g in resto))
    print("\n".join(lines)); return cnt

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo"); ap.add_argument("--schema"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true"); ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    sp = Path(a.schema) if a.schema else (Path("docs/requirements-schema.json") if Path("docs/requirements-schema.json").exists() else DEFAULT_SCHEMA)
    schema = json.loads(sp.read_text(encoding="utf-8"))
    reqs, gaps = build_gaps(Path(a.arquivo).read_text(encoding="utf-8"), schema)
    cnt = render(reqs, gaps, a)
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
