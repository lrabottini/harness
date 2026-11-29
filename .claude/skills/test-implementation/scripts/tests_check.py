#!/usr/bin/env python3
"""Checador estático da implementação de testes (test-implementation).

Uso:
  tests_check.py --tests tests/ --cenarios docs/specs/<feature>/04-test-scenarios.md --evidence docs/specs/<feature>/evidence/red.txt
  opções: --all | --json | --max-blocking 5 | --rules docs/test-impl-rules.json

Confere o que pode ser verificado sem executar a suíte: vínculo de cada teste com CEN-xxx, asserção presente,
asserção trivial, skip sem ticket, sleep fixo, relógio e aleatoriedade sem controle, dublês em excesso,
captura vazia, dado pessoal, nível do cenário x pasta do teste, cobertura dos cenários P1 e evidência de red.
A execução dos testes e o cálculo de cobertura são da test-execution. Código de saída 1 se houver bloqueante."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_RULES = HERE.parent / "schema" / "test-impl-rules.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
EXTS = {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".cs", ".go"}
SKIP_DIRS = {"node_modules", "bin", "obj", ".git", "target", "dist", "__pycache__", ".venv", "venv"}

DECL = {
    ".py": re.compile(r"^\s*(?:async\s+)?def\s+(test\w*)\s*\("),
    ".js": re.compile(r"^\s*(?:it|test)\s*\(\s*['\"`]([^'\"`]+)"),
    ".jsx": re.compile(r"^\s*(?:it|test)\s*\(\s*['\"`]([^'\"`]+)"),
    ".ts": re.compile(r"^\s*(?:it|test)\s*\(\s*['\"`]([^'\"`]+)"),
    ".tsx": re.compile(r"^\s*(?:it|test)\s*\(\s*['\"`]([^'\"`]+)"),
    ".go": re.compile(r"^func\s+(Test\w+)\s*\("),
}
ANNOT = {".java": re.compile(r"@Test\b"), ".kt": re.compile(r"@Test\b"), ".cs": re.compile(r"\[(Fact|Test|TestMethod|Theory)\]")}
JVM_NAME = re.compile(r"\b(?:void|fun)\s+(\w+)\s*\(")
ASSERT_ANY = re.compile(r"\bassert\b|pytest\.raises|self\.assert|\bexpect\(|\bassertThat\b|\bassertEquals\b|\bassertTrue\b|"
                        r"\bassertFalse\b|\bassertThrows\b|Assert\.|\.Should\(|\bShould\(|\bt\.(Error|Fatal)|\brequire\.|\bassert\.")
TRIVIAL = re.compile(r"\bassert\s+True\b|expect\(true\)\.toBe\(true\)|assertTrue\(true\)|Assert\.IsTrue\(true\)|"
                     r"\bassert\s+1\s*==\s*1|assertEquals\((\w+),\s*\1\)|expect\((\d+)\)\.toBe\(\2\)")
SKIP = re.compile(r"pytest\.mark\.skip|\.skip\(|\bxit\(|\bxdescribe\(|@Disabled|\[Ignore|t\.Skip\(|pytest\.skip\(|@Ignore|"
                  r"\bpending\(|quarantine|quarentena|@flaky|@Flaky")
TICKET = re.compile(r"\b(?!(?:CEN|FF|QAS|RNF|RF|RN|OP|MSG|CAP|DA|BUG)-)[A-Z]{2,}-\d+\b|#\d+|ticket:")
SLEEP = re.compile(r"time\.sleep\(|Thread\.sleep\(|\bsleep\(|setTimeout\(|Task\.Delay\(|time\.Sleep\(|Thread\.Sleep\(")
CLOCK = re.compile(r"datetime\.now\(|datetime\.utcnow\(|new Date\(\)|Date\.now\(|DateTime\.(Now|UtcNow)\b|LocalDateTime\.now\(|"
                   r"System\.currentTimeMillis\(|time\.Now\(\)|Instant\.now\(")
CLOCK_OK = re.compile(r"clock|relogio|freeze|frozen|fake_time|injet|Clock\b", re.I)
RANDOM = re.compile(r"random\.|Math\.random\(|uuid4\(|Guid\.NewGuid\(|new Random\(|faker\.", re.I)
SEED_OK = re.compile(r"seed|Random\(\d+\)", re.I)
EMPTY_CATCH = re.compile(r"except\s*(\w+\s*)?:\s*pass\b|catch\s*(\([^)]*\))?\s*\{\s*\}")
MOCK = re.compile(r"jest\.(fn|mock|spyOn)\(|\bMock\(|\bmock\(|Mockito\.mock\(|Substitute\.For<|\bMagicMock\(|\bpatch\(|sinon\.(stub|spy|mock)")
MOCK_INT = re.compile(r"Repositor|Session|Connection|\bdb\b|Db\b|Database", re.I)
CEN_REF = re.compile(r"CEN-\d+")
FF_REF = re.compile(r"\bFF-\d+\b|\bBUG-\d+\b")
CEN_HEAD = re.compile(r"^###\s+(CEN-\d+)\b")

def norm(s):
    return (s or "").lower()

def list_tests(root):
    p = Path(root)
    if p.is_file(): return [p]
    out = []
    for f in p.rglob("*"):
        if not f.is_file() or f.suffix not in EXTS: continue
        if any(part in SKIP_DIRS for part in f.parts): continue
        if "test" in f.name.lower() or "spec" in f.name.lower() or "tests" in [x.lower() for x in f.parts]:
            out.append(f)
    return sorted(out)

def declarations(path, text):
    lines = text.splitlines()
    out = []
    if path.suffix in DECL:
        for i, l in enumerate(lines):
            m = DECL[path.suffix].search(l)
            if m: out.append((i, m.group(1)))
    elif path.suffix in ANNOT:
        pending = False
        for i, l in enumerate(lines):
            if ANNOT[path.suffix].search(l):
                pending = True; continue
            if pending:
                m = JVM_NAME.search(l)
                if m:
                    out.append((i, m.group(1))); pending = False
    return out

def parse_cenarios(md):
    cen, cur = {}, None
    for line in md.splitlines():
        h = CEN_HEAD.match(line)
        if h:
            cur = h.group(1); cen[cur] = {"nivel": "", "prioridade": ""}; continue
        if cur:
            m = re.match(r"^- nivel:\s*(\S+)", line)
            if m: cen[cur]["nivel"] = norm(m.group(1))
            m = re.match(r"^- prioridade:\s*(P\d)", line)
            if m: cen[cur]["prioridade"] = m.group(1)
    return cen

def analyse(path, text, cen, rules, add, refs):
    lines = text.splitlines()
    rel = path.as_posix()
    lower = rel.lower()
    D = rules["destinatarios"]
    cens_here = set(CEN_REF.findall(text))
    for cid in cens_here: refs[cid].append(rel)

    # nível do cenário x pasta do teste
    for cid in sorted(cens_here):
        nv = cen.get(cid, {}).get("nivel", "")
        if nv == "e2e" and not any(k in lower for k in rules["niveis_por_pasta"]["e2e"]):
            add("importante", D["qualidade"], f"{rel}:{cid}", f"{cid} é e2e, mas o teste está fora de uma pasta e2e. Mover para tests/e2e/?", "Nível errado na pasta faz a suíte rápida carregar teste lento.")
        if nv == "unitario" and any(k in lower for k in rules["niveis_por_pasta"]["unitario_proibido_em"]):
            add("importante", D["qualidade"], f"{rel}:{cid}", f"{cid} é unitário, mas o teste está em pasta de integração ou e2e. Mover para testes unitários?", "Teste unitário dependente de infraestrutura perde a velocidade e a precisão.")

    # nível de arquivo
    for i, l in enumerate(lines, 1):
        if SLEEP.search(l):
            add("importante", D["qualidade"], f"{rel}:{i}", f"Espera fixa na linha {i}. Qual condição o teste deve aguardar (evento, estado, resposta)?", "Sleep fixo é a principal causa de teste lento e instável.", None, "esperar por condição com tempo limite")
            break
    if CLOCK.search(text) and not CLOCK_OK.search(text):
        add("importante", D["qualidade"], rel, "O teste usa relógio real. Injete o relógio (clock ou fake_time) e fixe a data do cenário.", "Teste que depende da data real passa hoje e falha amanhã.")
    if RANDOM.search(text) and not SEED_OK.search(text):
        add("importante", D["qualidade"], rel, "Há aleatoriedade sem seed. Fixe e registre a seed usada.", "Falha aleatória não se reproduz e fica sem diagnóstico.")
    if EMPTY_CATCH.search(text):
        add("bloqueante", D["qualidade"], rel, "Há captura de erro vazia. Remova ou asserte o erro esperado.", "Captura vazia faz o teste passar mesmo quando o código quebra.")
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        for lvl, cat, ln, _ in scan_text(text):
            if lvl == "high":
                add("bloqueante", D["pii"], f"{rel}:{ln}", f"O teste contém {cat} na linha {ln}. Use massa sintética (harness:allow-synthetic ou dado inválido).", "Dado real em teste viola a LGPD e vai para o log do CI.")
    except Exception:
        pass
    if "integra" in lower and MOCK.search(text) and MOCK_INT.search(text):
        add("importante", D["qualidade"], rel, "Teste de integração com dublê de banco ou sessão. Use a dependência real (container) ou um fake documentado.", "Dublê de fronteira faz o teste de integração provar só o dublê.")

    # nível de cada teste
    decls = declarations(path, text)
    bounds = [(decls[k][0], decls[k + 1][0] if k + 1 < len(decls) else len(lines), decls[k][1]) for k in range(len(decls))]
    for start, end, name in bounds:
        block = "\n".join(lines[start:end])
        ctx = "\n".join(lines[max(0, start - 3):start])
        full = ctx + "\n" + block
        where = f"{rel}::{name}"
        if not (CEN_REF.search(full + " " + name) or FF_REF.search(full + " " + name)):
            add("bloqueante", D["cobertura"], where, "Teste sem cenário CEN-xxx. Qual cenário ele prova? Inclua o identificador no nome ou em comentário.", "Teste sem origem não se sabe se ainda é necessário.")
        if SKIP.search(full):
            window = "\n".join(lines[max(0, start - rules["ticket_window_linhas"]):min(len(lines), end)])
            if not TICKET.search(window):
                add("bloqueante", D["skip"], where, "Teste desativado sem ticket. Abra o ticket e referencie-o no marcador.", "Teste desativado sem prazo vira teste que nunca volta.")
            continue
        if not ASSERT_ANY.search(block):
            add("bloqueante", D["qualidade"], where, "Teste sem asserção. Qual resultado observável ele verifica?", "Teste sem asserção passa com qualquer código.")
        elif TRIVIAL.search(block):
            add("bloqueante", D["qualidade"], where, "Asserção trivial (sempre verdadeira). Troque por verificação do resultado esperado.", "Asserção trivial é teste que nunca falha.")
        if len(MOCK.findall(block)) > rules["mock_max_por_teste"]:
            add("importante", D["qualidade"], where, f"Mais de {rules['mock_max_por_teste']} dublês no mesmo teste. Qual fronteira real pode ser usada, ou o teste está fazendo demais?", "Muitos dublês acoplam o teste à implementação.")
        if end - start > rules["test_max_linhas"]:
            add("desejável", D["qualidade"], where, f"Teste com mais de {rules['test_max_linhas']} linhas. Dá para dividir em um comportamento por teste?", "Teste longo tem várias razões para falhar e é difícil de diagnosticar.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tests", required=True)
    ap.add_argument("--cenarios", required=True)
    ap.add_argument("--evidence")
    ap.add_argument("--rules")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    rules = json.loads(Path(a.rules or DEFAULT_RULES).read_text(encoding="utf-8"))
    D = rules["destinatarios"]
    cen_md = Path(a.cenarios).read_text(encoding="utf-8")
    cen = parse_cenarios(cen_md)
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})

    refs = defaultdict(list)
    files = list_tests(a.tests)
    if not files:
        add("bloqueante", D["cobertura"], a.tests, "Não há arquivo de teste no caminho informado. Onde estão os testes desta feature?", "Sem teste não há G4.")
    for f in files:
        analyse(f, f.read_text(encoding="utf-8", errors="ignore"), cen, rules, add, refs)

    # cobertura dos cenários
    for cid, meta in sorted(cen.items()):
        if meta["nivel"] == "exploratorio": continue
        if cid not in refs:
            sev = "bloqueante" if meta["prioridade"] == "P1" else "importante"
            add(sev, D["cobertura"], cid, f"{cid} ({meta['prioridade']}) não tem teste implementado. Qual arquivo o implementa?", "Cenário sem teste é promessa não verificada.", None, "arquivo do teste com CEN-xxx no nome ou comentário")
    for cid in sorted(set(refs) - set(cen)):
        add("bloqueante", D["cobertura"], cid, f"Os testes citam {cid}, que não existe em 04-test-scenarios.md. Qual é o cenário correto?", "Referência a cenário inexistente quebra a rastreabilidade.")

    # evidência de red
    ev_p = Path(a.evidence) if a.evidence else None
    if not ev_p or not ev_p.exists():
        add("bloqueante", D["evidencia"], "evidence/red.txt", "A evidência de red não existe. Rode a suíte antes da implementação e registre a saída.", "Sem evidência de red não se sabe se os testes falhavam pelo motivo certo.", None, "saída da execução com as falhas")
    else:
        ev = ev_p.read_text(encoding="utf-8", errors="ignore")
        for ln, l in enumerate(ev.splitlines(), 1):
            if any(p in l for p in rules["setup_error_patterns"]):
                add("bloqueante", D["qualidade"], f"red:linha {ln}", f"O red está falhando por erro de setup na linha {ln}. Corrija a configuração e rode de novo.", "Red por setup não prova a regra; o teste falharia mesmo com o código certo.")
        for cid in sorted(refs):
            meta = cen.get(cid)
            if not meta or meta["nivel"] == "exploratorio": continue
            sev = "bloqueante" if meta["prioridade"] == "P1" else "importante"
            linhas = [l for l in ev.splitlines() if cid in l]
            if not linhas:
                add(sev, D["evidencia"], cid, f"{cid} não aparece na evidência de red. Qual teste falhou e com que saída?", "Teste sem red visto pode estar verde por engano.")
            elif not any(any(m in l for m in rules["fail_markers"]) for l in linhas):
                add(sev, D["evidencia"], cid, f"A evidência de {cid} não mostra falha. O teste passou antes do código existir?", "Teste que passa sem o código não prova nada.")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "G4 NÃO APROVADO (há bloqueantes)" if cnt["bloqueante"] else ("G4 APROVÁVEL (há ressalvas)" if cnt["importante"] else "G4 OK")
    if a.json:
        print(json.dumps({"testes_arquivos": len(files), "cenarios": len(cen), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Lacunas da implementação de testes em {a.tests}",
               f"{len(files)} arquivos · {len(cen)} cenários · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes · {cnt['desejável']} desejáveis → **{verdict}**", ""]
        if a.all: rodada, titulo = gaps, "Todas as lacunas"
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
                if g["formato"]: out.append(f"- Formato da resposta: {g['formato']}")
        resto = [g for g in gaps if g not in rodada]
        if resto:
            out.append("\n## Na fila (não perguntar agora)")
            out.append(", ".join(f"{g['id']} {g['item']} ({g['prioridade']})" for g in resto))
        print("\n".join(out))
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
