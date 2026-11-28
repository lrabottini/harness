#!/usr/bin/env python3
"""Checador da evidência de execução (test-execution). Não executa testes: confere a evidência.

Uso:
  execution_check.py --evidence docs/specs/<feature>/evidence [--config .claude/harness.config.json]
  opções: --all | --json | --max-blocking 5
Código de saída 1 se houver bloqueante."""
import argparse, json, re, sys, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
CLASSES = {  # classe da falha -> destino obrigatório
    "regra": "feature-development",
    "setup": "test-execution",
    "ambiente": "infraestrutura",
    "dado": "test-implementation",
    "instabilidade": "test-implementation",
}
SETUP_RX = re.compile(r"ModuleNotFoundError|ImportError|SyntaxError|NameError|CS0246|CS1002|Cannot find module|No module named|error TS", re.I)
ENV_RX = re.compile(r"Connection refused|timed out|ECONNREFUSED|no such host|Docker|container", re.I)
ETAPAS = {"commit", "pr", "merge", "noturno", "release"}
D = {"exec": "Dev (executa e registra)", "qa": "QA / test lead", "infra": "Infraestrutura", "seg": "Segurança", "lider": "Tech lead"}

def norm(s):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower()

def kv(path):
    out = {}
    if not path.exists(): return out
    for l in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"^\s*-?\s*([a-zA-Z_ ]+?)\s*:\s*(.+?)\s*$", l)
        if m: out[norm(m.group(1)).replace(" ", "_")] = m.group(2)
    return out

def junit(path):
    root = ET.parse(path).getroot()
    tests, fails, msgs = 0, {}, {}
    for tc in root.iter("testcase"):
        tests += 1
        name = f"{tc.get('classname', '')}::{tc.get('name', '')}".strip(":")
        f = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
        if f is not None:
            fails[name] = True
            msgs[name] = (f.get("message") or "") + " " + (f.text or "")
    return tests, fails, msgs

def parse_classificacao(path):
    out = {}
    if not path.exists(): return out
    for l in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "|" not in l or l.strip().startswith("#"): continue
        cells = [c.strip().strip("-").strip() for c in l.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0] and not set(cells[0]) <= set("-: "):
            out[cells[0]] = {"classe": norm(cells[1]), "destino": norm(cells[2])}
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--config")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    ev = Path(a.evidence)
    cfg = {}
    if a.config and Path(a.config).exists():
        cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    cov_min = cfg.get("coverage_min", 80)
    mut_min = cfg.get("mutation_min", 80)
    est_min = cfg.get("estabilidade_primeira_min", 98)
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})

    # 1. execução registrada e reproduzível
    exe = kv(ev / "execucao.md")
    for k in ("comando", "commit", "runtime", "data", "etapa", "ambiente"):
        if not exe.get(k):
            add("bloqueante", D["exec"], f"execucao.{k}", f"A evidência não registra ‘{k}’. Sem isso ninguém reproduz a execução.", "Execução que não se reproduz não serve de prova.", None, "ver templates/execucao.md")
    if exe.get("commit") and not re.fullmatch(r"[0-9a-f]{7,40}", exe["commit"]):
        add("bloqueante", D["exec"], "execucao.commit", "O commit registrado não é um hash válido.", "Sem commit exato a evidência não se liga ao código testado.", None, "hash de 7 a 40 caracteres")
    if exe.get("etapa") and norm(exe["etapa"]) not in ETAPAS:
        add("bloqueante", D["qa"], "execucao.etapa", f"Etapa ‘{exe['etapa']}’ não existe. Use commit, pr, merge, noturno ou release.", "A etapa define quais testes eram obrigatórios.", None, " | ".join(sorted(ETAPAS)))
    if exe.get("ordem", "").lower().startswith("aleat") and not exe.get("seed"):
        add("bloqueante", D["exec"], "execucao.seed", "A ordem foi aleatória e não há seed registrada. A falha não se reproduz sem ela.", "Ordem aleatória sem seed é falha que não se reproduz.", None, "seed: <número>")

    # 2. saída dos testes (JUnit)
    xml_p = ev / "junit.xml"
    fails, msgs, total = {}, {}, 0
    if not xml_p.exists():
        add("bloqueante", D["exec"], "junit.xml", "Não há saída JUnit XML. Sem ela não se sabe o que passou.", "Resumo escrito não é evidência verificável.", None, "gerar com o runner (--junitxml ou equivalente)")
    else:
        total, fails, msgs = junit(xml_p)

    # 3. classificação de cada falha
    cls = parse_classificacao(ev / "classificacao-falhas.md")
    for name in sorted(fails):
        if name not in cls:
            add("bloqueante", D["qa"], name, f"A falha ‘{name}’ não está classificada. Regra, setup, ambiente, dado ou instabilidade?", "Falha sem classificação é diagnóstico por opinião.", None, "linha em classificacao-falhas.md")
            continue
        c = cls[name]
        if c["classe"] not in CLASSES:
            add("bloqueante", D["qa"], name, f"A classe ‘{c['classe']}’ não existe. Use regra, setup, ambiente, dado ou instabilidade.", "Classe fora do modelo quebra o roteamento.", None, " | ".join(CLASSES))
        elif c["destino"] != CLASSES[c["classe"]]:
            add("bloqueante", D["lider"], name, f"‘{name}’ é classe {c['classe']}, mas o destino ‘{c['destino']}’ não é o esperado ({CLASSES[c['classe']]}).", "Roteamento errado manda a correção para o dono errado.", None, CLASSES[c["classe"]])
        if c["classe"] == "regra" and SETUP_RX.search(msgs.get(name, "")):
            add("bloqueante", D["exec"], name, f"‘{name}’ foi classificada como regra, mas a mensagem é de setup. Corrija a classificação.", "Erro de setup não prova que a regra está errada.", None, "classe setup")
        if c["classe"] == "setup" and not SETUP_RX.search(msgs.get(name, "")):
            add("importante", D["exec"], name, f"‘{name}’ foi classificada como setup, mas a mensagem não parece de setup. Confira.", "Classificação errada esconde falha real.")
    if fails and not total:
        add("bloqueante", D["exec"], "junit", "O XML tem falhas e nenhum teste lido. Verifique o arquivo.", "Evidência inconsistente.")

    # 4. afirmação de sucesso não pode contrariar a saída
    texto_exe = (ev / "execucao.md").read_text(encoding="utf-8", errors="ignore") if (ev / "execucao.md").exists() else ""
    if fails and re.search(r"\b(passou|passaram|verde|verdes|aprovad[oa]s?|funciona|funcionou|sucesso|todos os testes)\b", norm(texto_exe)):
        add("bloqueante", D["lider"], "execucao.md", f"O registro afirma sucesso, mas há {len(fails)} teste(s) falhando.", "Afirmação de verde com falha é o erro mais caro desta skill.", None, "relatar as falhas e a classificação")

    # 5. cobertura
    cov = kv(ev / "cobertura.md")
    for key, label in (("linhas", "linhas"), ("ramos", "ramos")):
        if not cov.get(key):
            add("bloqueante", D["qa"], f"cobertura.{key}", f"Falta a cobertura de {label}. Relatório de linhas e de ramos é obrigatório.", "Cobertura só de linhas esconde ramos não testados.", None, f"{key}: NN")
        else:
            v = float(re.sub(r"[^0-9.]", "", cov[key]) or 0)
            if v < cov_min:
                add("bloqueante", D["qa"], f"cobertura.{key}", f"Cobertura de {label} em {v:.1f}%, abaixo do mínimo de {cov_min}%.", "Abaixo do mínimo, a regra não tem prova suficiente.", None, f"≥ {cov_min}")
    if not cov.get("regras_criticas"):
        add("importante", D["qa"], "cobertura.regras_criticas", "Não há cobertura das regras críticas separada.", "Cobertura média esconde regra crítica descoberta.", None, "regras_criticas: NN")

    # 6. mutação
    mut = kv(ev / "mutacao.md")
    if not mut:
        add("importante", D["qa"], "mutacao", "Não há relatório de mutação. Ele é obrigatório para regras de risco 9 com cálculo.", "Cobertura não mede se a asserção detecta alteração.", None, "mutantes, mortos e lista de sobreviventes")
    else:
        try:
            n, m = int(mut.get("mutantes", 0)), int(mut.get("mortos", 0))
            pct = 100.0 * m / n if n else 0
            if pct < mut_min:
                add("importante", D["qa"], "mutacao", f"Mutantes mortos em {pct:.1f}%, abaixo de {mut_min}%.", "Asserção fraca passa mutações sem ser detectada.", None, f"≥ {mut_min}%")
        except ValueError:
            add("bloqueante", D["qa"], "mutacao", "Os campos mutantes e mortos não são números.", "Relatório ilegível não serve de prova.")
        texto_mut = (ev / "mutacao.md").read_text(encoding="utf-8", errors="ignore")
        for l in texto_mut.splitlines():
            if re.match(r"^\s*-\s*MUT-\d+", l) and not re.search(r"decis[aã]o\s*:", norm(l)):
                add("bloqueante", D["qa"], l.strip()[2:24], "Mutante sobrevivente sem decisão (matar, aceitar com motivo ou corrigir o teste).", "Sobrevivente sem decisão é falha de cobertura que ninguém viu.", None, "decisão: matar | aceitar (motivo) | corrigir teste")

    # 7. estabilidade e quarentena
    est_p = ev / "estabilidade.md"
    est = kv(est_p)
    if est_p.exists():
        try:
            taxa = float(est.get("taxa_verde_primeira", "0"))
            if taxa < est_min:
                add("importante", D["qa"], "estabilidade", f"Taxa de execuções verdes na primeira tentativa em {taxa:.1f}%, abaixo de {est_min}%.", "Teste instável consome confiança do pipeline e atrasa o time.", None, f"≥ {est_min}%")
        except ValueError:
            pass
        for l in est_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if l.strip().startswith("|") and len(cells) == 4 and cells[1].isdigit():
                nome, exe_n, falhas, estado = cells[0], int(cells[1]), int(cells[2]), cells[3]
                if 0 < falhas < exe_n:
                    if not re.search(r"quarentena", norm(estado)) and not re.search(r"correc|corrig", norm(estado)):
                        add("bloqueante", D["qa"], nome, f"‘{nome}’ é instável ({falhas}/{exe_n} falhas) e não está em quarentena nem em correção.", "Teste instável sem dono vira ruído ignorado.", None, "quarentena com ticket e prazo, ou correção em andamento")
                    elif re.search(r"quarentena", norm(estado)) and not re.search(r"TKT-\d+|[A-Z]{2,}-\d+", estado):
                        add("bloqueante", D["qa"], nome, f"‘{nome}’ está em quarentena sem ticket.", "Quarentena sem ticket não tem dono nem prazo.", None, "TKT-123, prazo AAAA-MM-DD")
                    elif re.search(r"quarentena", norm(estado)) and not re.search(r"\d{4}-\d{2}-\d{2}", estado):
                        add("bloqueante", D["qa"], nome, f"‘{nome}’ está em quarentena sem prazo de saída.", "Quarentena sem prazo vira teste desativado para sempre.", None, "prazo AAAA-MM-DD")
    else:
        add("importante", D["qa"], "estabilidade", "Não há medição de estabilidade. Rode o repeat_runs.py.", "Sem reexecução não se sabe se os testes são determinísticos.", None, "estabilidade.md")

    # 8. não executado
    nexe_p = ev / "nao-executado.md"
    if not nexe_p.exists() or not nexe_p.read_text(encoding="utf-8", errors="ignore").strip():
        add("bloqueante", D["qa"], "nao-executado", "Falta o registro do que não foi executado (use ‘nenhum’ se for o caso).", "Relatório sem o não executado parece completo e não é.", None, "lista com motivo, ou 'nenhum'")

    # 9. segurança dinâmica
    dast = kv(ev / "dast.md")
    if not dast:
        add("importante", D["seg"], "dast", "Não há relatório de segurança dinâmica (DAST ou testes de abuso executados).", "A análise estática não pega falha de execução.", None, "dast.md com altos e justificados")
    else:
        try:
            altos, just = int(dast.get("altos", 0)), int(dast.get("justificados", 0))
            if altos > just:
                add("bloqueante", D["seg"], "dast", f"{altos} achado(s) alto(s) e {just} justificado(s). Os demais bloqueiam a entrega.", "Achado alto sem decisão é risco aceito sem dono.", None, "corrigir ou justificar com dono e prazo")
        except ValueError:
            add("bloqueante", D["seg"], "dast", "Os campos altos e justificados não são números.", "Relatório ilegível não serve de prova.")

    # 10. bisect, quando existir
    bis = kv(ev / "bisect.md")
    if (ev / "bisect.md").exists() and not bis.get("commit_culpado"):
        add("importante", D["exec"], "bisect", "O bisect não identificou o commit que introduziu a falha.", "Regressão sem commit culpado continua sem causa.", None, "commit_culpado: <hash>")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "EXECUÇÃO NÃO COMPROVADA (há bloqueantes)" if cnt["bloqueante"] else ("EXECUÇÃO COMPROVADA (há ressalvas)" if cnt["importante"] else "EXECUÇÃO COMPROVADA")
    if a.json:
        print(json.dumps({"testes": total, "falhas": len(fails), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Checagem da evidência de execução em {ev}", f"{total} testes · {len(fails)} falhas · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes · {cnt['desejável']} desejáveis → **{verdict}**", ""]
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
