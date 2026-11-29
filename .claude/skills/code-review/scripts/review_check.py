#!/usr/bin/env python3
"""Revisão de código como staff: pré-triagem automática do diff e validação do relatório de revisão.

Uso:
  review_check.py --feature-dir docs/specs/<f> --diff-file mudanca.patch --autor <papel> --revisor <papel> \
                  --revisao docs/specs/<f>/evidence/revisao/REVISAO-001.md [--root .] [--today AAAA-MM-DD] [--all] [--json]
Código de saída 1 se houver bloqueante. A revisão continua sendo humana: o checador confere processo, consistência
do veredito, independência, evidência de execução e a retroalimentação das falhas encontradas."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
# mudança concreta padrão por tipo de achado da pré-triagem; a revisão refina antes de enviar à implementação
SUG_PADRAO = [
    ("supressão de aviso", "Corrigir a causa do aviso; se for falso positivo, documentar a prova no código e no relatório", "teste que falharia sem a correção"),
    ("async void", "Trocar por async Task e propagar a exceção ao chamador", "teste de exceção propagada ao chamador"),
    ("bloqueio de código assíncrono", "Usar await no lugar de .Result ou .Wait()", "teste sem deadlock sob concorrência"),
    ("espera fixa", "Esperar por condição com tempo limite no lugar do sleep", "teste de espera por evento"),
    ("SQL montado", "Usar consulta parametrizada (parâmetros do driver ou ORM)", "caso de injeção em tests/seguranca (SEC-INJ)"),
    ("consulta dentro de laço", "Carregar os itens em lote (Include, IN ou join) antes do laço", "teste que conta as consultas"),
    ("número mágico", "Extrair para constante nomeada com origem na spec", "teste que usa a constante"),
    ("bloco contínuo", "Extrair função com nome que descreva a responsabilidade", "testes existentes continuam verdes"),
    ("teste desativado", "Reativar o teste ou vincular a ticket com prazo", "teste reativado passa"),
    ("limite reduzido", "Restaurar o limite anterior; mudança de limite exige decisão do dono do gate", "gate roda com o limite restaurado"),
]
DEFAULT_SERVICO = ("Descrever a correção concreta", "a definir")
DEFAULT_SCHEMA = HERE.parent / "schema" / "review-rules.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
TEST_RX = re.compile(r"(^|/)(tests?|specs?)/|(test|spec)[^/]*\.(py|cs|java|kt|ts|tsx|js|jsx|go)$|\.(test|spec)\.[jt]sx?$|Tests?\.(cs|java|kt)$", re.I)
CONFIG_RX = re.compile(r"\.(json|ya?ml|xml|props|runsettings|config)$|jest|coverlet|pyproject|setup\.cfg", re.I)
ACHADO_RX = re.compile(r"^- \[(bloqueador|alto|médio|medio|sugestão|sugestao|nit|pergunta|elogio)\]\s+(.+)$", re.I)

def norm(s):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower()

def parse_diff(text):
    files, cur, old = {}, None, None
    for line in text.splitlines():
        if line.startswith("--- "):
            p = line[4:].strip(); old = None if p == "/dev/null" else p.removeprefix("a/")
        elif line.startswith("+++ "):
            p = line[4:].strip()
            key = old if p == "/dev/null" else p.removeprefix("b/")
            cur = files.setdefault(key or "?", {"added": [], "removed": []})
        elif line.startswith("diff --git"):
            cur = None
        elif cur is not None and line.startswith("+"):
            cur["added"].append(line[1:])
        elif cur is not None and line.startswith("-"):
            cur["removed"].append(line[1:])
    return files

def meta(md, key):
    m = re.search(rf"^\s*-?\s*{key}\s*:\s*(.+)$", md, re.I | re.M)
    return m.group(1).strip() if m else ""

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--diff-file", required=True)
    ap.add_argument("--autor", required=True)
    ap.add_argument("--revisor", required=True)
    ap.add_argument("--revisao")
    ap.add_argument("--root", default=".")
    ap.add_argument("--etapa", default="pr", choices=["pr", "merge", "release"])
    ap.add_argument("--gerar-sugestoes", help="grava rascunho de sugestões de correção a partir da pré-triagem")
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    S = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    P, L = S["padroes"], S["limites"]
    fdir, root = Path(a.feature_dir), Path(a.root)
    gaps, pre = [], []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})
    def achado_pre(label, loc, texto):
        pre.append({"rotulo": label, "local": loc, "texto": texto})

    # 1. independência
    if norm(a.autor).strip() == norm(a.revisor).strip():
        add("bloqueante", "Tech lead", "independência", "Autor e revisor são a mesma pessoa. Quem revisa?", "Revisão sem independência não encontra o que o autor não viu.", None, "revisor diferente do autor")

    diff = Path(a.diff_file).read_text(encoding="utf-8", errors="ignore")
    files = parse_diff(diff)
    prod = {k: v for k, v in files.items() if not TEST_RX.search(k)}
    tests = {k: v for k, v in files.items() if TEST_RX.search(k)}
    total = sum(len(v["added"]) + len(v["removed"]) for v in files.values())

    # 2. pré-triagem: tamanho e coesão
    if total > L["linhas_por_revisao"] or len(files) > L["arquivos_por_revisao"]:
        add("importante", "Autor (feature-development)", "tamanho", f"A mudança tem {len(files)} arquivos e {total} linhas. Divida em fatias antes de revisar.", "Revisão de PR grande perde qualidade: a atenção cai depois de algumas centenas de linhas.", None, f"até {L['arquivos_por_revisao']} arquivos e {L['linhas_por_revisao']} linhas")
    if prod and not tests:
        add("importante", "Autor (feature-development)", "testes", "A mudança altera produção e nenhum teste do diff. Quais testes cobrem essa mudança?", "Mudança sem teste no mesmo PR precisa de prova de cobertura existente.")

    for path, f in files.items():
        added = f["added"]
        is_test = bool(TEST_RX.search(path))
        if not is_test:
            # supressão de aviso
            for i, l in enumerate(added, 1):
                if re.search(P["supressao_aviso"], l):
                    achado_pre("médio", f"{path}:{i}", "supressão de aviso do analisador sem justificativa")
                    break
            # async void, bloqueio assíncrono, espera fixa
            for i, l in enumerate(added, 1):
                if re.search(P["async_void"], l):
                    achado_pre("médio", f"{path}:{i}", "método async void: exceções não podem ser capturadas pelo chamador")
                if re.search(P["bloqueio_async"], l) and "await" not in l:
                    achado_pre("médio", f"{path}:{i}", "bloqueio de código assíncrono (.Result ou .Wait()) pode causar deadlock")
                if re.search(P["espera_fixa"], l):
                    achado_pre("médio", f"{path}:{i}", "espera fixa em código de produção")
            # SQL concatenado: triagem rápida, confirmação é do security-testing
            for i, l in enumerate(added, 1):
                if re.search(P["sql_concatenado"], l, re.I):
                    achado_pre("alto", f"{path}:{i}", "possível SQL montado por concatenação (confirmação: security-testing)")
            # N+1: consulta dentro de laço (janela de 4 linhas)
            for i, l in enumerate(added):
                if re.search(P["consulta"], l) and any(re.search(P["laco"], x) for x in added[max(0, i - 4):i]):
                    achado_pre("médio", f"{path}:{i+1}", "possível consulta dentro de laço (N+1)")
            # número mágico em condição
            for i, l in enumerate(added, 1):
                for m in re.finditer(P["numero_magico"], l):
                    if m.group(2) not in S["linhas_sem_numero_magico"]:
                        achado_pre("nit", f"{path}:{i}", f"número mágico {m.group(2)} em condição: nomeie a constante")
                        break
            # bloco extenso
            run = best = 0
            for l in added:
                run = run + 1 if l.strip() else 0
                best = max(best, run)
            if best > 80:
                achado_pre("sugestão", path, f"bloco contínuo de {best} linhas: avalie extrair funções")
        else:
            for i, l in enumerate(added, 1):
                if re.search(r"\.skip\(|@Ignore|@Disabled|xit\(|pytest\.mark\.skip", l):
                    achado_pre("bloqueador", f"{path}:{i}", "teste desativado no diff")
                    break

    # configuração: limite reduzido (anti-gaming)
    for path, f in files.items():
        if CONFIG_RX.search(path):
            for rem in f["removed"]:
                m = re.search(r"(coverage|threshold|min|minimo|mínimo)\w*\D+(\d+(?:\.\d+)?)", rem, re.I)
                if not m: continue
                for add_l in f["added"]:
                    m2 = re.search(r"(coverage|threshold|min|minimo|mínimo)\w*\D+(\d+(?:\.\d+)?)", add_l, re.I)
                    if m2 and m2.group(1).lower() == m.group(1).lower() and float(m2.group(2)) < float(m.group(2)):
                        achado_pre("bloqueador", path, f"limite reduzido de {m.group(2)} para {m2.group(2)}: gate enfraquecido")

    for p in pre:
        if p["rotulo"] in S["rotulos_que_bloqueiam"]:
            add("bloqueante", "Revisor (staff)", p["local"], f"Pré-triagem: {p['texto']}.", "Achado que bloqueia detectado automaticamente antes da revisão humana.")
        elif p["rotulo"] == "médio":
            add("importante", "Autor (feature-development)", p["local"], f"Pré-triagem: {p['texto']}.", "Achado médio precisa de resposta ou correção antes do merge.")
        else:
            add("desejável", "Autor (feature-development)", p["local"], f"Pré-triagem: {p['texto']}.", "Melhoria de manutenção, sem bloqueio.")

    # 2b. complexidade (Big O): estimativa estática contra o contrato declarado e validação empírica
    from complexidade import parse_hunks, estimate_functions, parse_label
    import bigo_empirico
    decl = {}
    decl_md = fdir / "evidence" / "complexidade.md"
    if decl_md.exists():
        header, rows = None, []
        for l in decl_md.read_text(encoding="utf-8", errors="ignore").splitlines():
            st = l.strip()
            if not st.startswith("|"): continue
            cells = [c.strip() for c in st.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells): continue
            if header is None:
                header = [norm(c) for c in cells]; continue
            rows.append(dict(zip(header, cells)))
        for r in rows:
            if r.get("funcao"):
                decl[r["funcao"]] = r
    est = []
    for arq, hunks in parse_hunks(diff).items():
        if TEST_RX.search(arq): continue
        for h in hunks:
            for f in estimate_functions([h]):
                f["arquivo"] = arq; est.append(f)
    for nome, d in decl.items():
        if parse_label(d.get("esperada", "")) is None:
            add("importante", "Arquiteto / tech lead", nome, f"A complexidade declarada de {nome} ({d.get('esperada','')}) não é reconhecida.", "Declaração ilegível não serve de critério, mesmo que a função não tenha sido alterada.", None, "O(1) | O(log n) | O(n) | O(n log n) | O(n²) | O(n² log n) | O(n³)")
    for f in est:
        if f["rank"] == (0, 0): continue
        d = decl.get(f["funcao"])
        razao = "; ".join(f["razoes"]) or "laços aninhados"
        if d is None:
            add("importante", "Autor (feature-development)", f["funcao"], f"{f['funcao']} tem complexidade estimada {f['complexidade']} e não está declarada em evidence/complexidade.md.", "Função com custo não declarado não tem critério para revisar nem para medir.", None, f"linha em evidence/complexidade.md: {f['funcao']} | {f['complexidade']} | sim/não | estática")
            continue
        dr = parse_label(d.get("esperada", ""))
        hot = norm(d.get("caminho quente", "")) in ("sim", "s")
        if dr is None:
            continue
        if f["rank"] > dr:
            sev = "bloqueante" if hot else "importante"
            add(sev, "Autor (feature-development)", f["funcao"], f"{f['funcao']} tem complexidade estimada {f['complexidade']}, acima da declarada {d['esperada']}. Razões: {razao}. Confirme com medição (bigo_empirico.py).", "Custo acima do declarado em caminho quente degrada o SLO antes de qualquer teste de carga.", None, f"≤ {d['esperada']} ou declarar a nova complexidade com justificativa")
    for nome, d in decl.items():
        val = d.get("validacao", "")
        m = re.search(r"empirica\s*:\s*(\S+)", norm(val))
        if not m: continue
        caminho = fdir / val.split(":", 1)[1].strip() if ":" in val else fdir / m.group(1)
        hot = norm(d.get("caminho quente", "")) in ("sim", "s")
        if not caminho.exists():
            add("importante", "Autor (feature-development)", nome, f"A medição de {nome} ({caminho.name}) não existe.", "Validação declarada e ausente não valida nada.", None, "CSV com n,tempo_ms de pelo menos 4 tamanhos")
            continue
        status, _, _, detalhe = bigo_empirico.analisar(caminho, d.get("esperada", "O(n)"))
        if status == "inconsistente":
            add("bloqueante" if hot else "importante", "Autor (feature-development)", nome, f"Validação empírica de {nome}: {detalhe}.", "A medição contradiz a complexidade declarada.", None, f"≤ {d.get('esperada','')}")
        elif status == "insuficiente":
            add("importante", "Autor (feature-development)", nome, f"A medição de {nome} não é conclusiva: {detalhe}.", "Medição inconclusiva não confirma nem refuta a complexidade.", None, "faixa de n ≥ 8x, ruído < 15%, 5 execuções por n")

    # 2c. rascunho de sugestões de correção (para a feature-development implementar)
    if a.gerar_sugestoes:
        linhas = ["# Sugestões de correção", f"Rascunho gerado a partir da pré-triagem em {a.today}. A revisão refina cada mudança antes do envio.", ""]
        for i, p in enumerate(pre, 1):
            mud, teste = DEFAULT_SERVICO
            for chave, m_, t_ in SUG_PADRAO:
                if chave in p["texto"]:
                    mud, teste = m_, t_; break
            linhas.append(f"- SUG-{i:03d} | rotulo: {p['rotulo']} | local: {p['local']} | mudança: {mud} | testes: {teste} | status: pendente")
        Path(a.gerar_sugestoes).parent.mkdir(parents=True, exist_ok=True)
        Path(a.gerar_sugestoes).write_text("\n".join(linhas) + "\n", encoding="utf-8")
        print(f"rascunho de sugestões gravado em {a.gerar_sugestoes} ({len(pre)} itens)")

    # 3. relatório de revisão
    rev = None
    if a.revisao:
        rp = Path(a.revisao)
        if not rp.exists():
            add("bloqueante", "Revisor (staff)", a.revisao, "O relatório de revisão não existe.", "Revisão sem registro não pode ser auditada nem bloquear.", None, "templates/REVISAO.md")
        else:
            rev = rp.read_text(encoding="utf-8", errors="ignore")
            veredito = meta(rev, "veredito")
            if veredito not in S["veredito"]:
                add("bloqueante", "Revisor (staff)", "veredito", f"O veredito ‘{veredito}’ não existe.", "Veredito fora do conjunto não define o que acontece no PR.", None, " | ".join(S["veredito"]))
            rev_autor, rev_revisor = meta(rev, "autor"), meta(rev, "revisor")
            if rev_autor and rev_revisor and norm(rev_autor) == norm(rev_revisor):
                add("bloqueante", "Tech lead", "relatório", "No relatório, autor e revisor são a mesma pessoa.", "Independência é condição da revisão.")
            achados = []
            for l in rev.splitlines():
                m = ACHADO_RX.match(l.strip())
                if m:
                    lab = norm(m.group(1)).replace("medio", "médio").replace("sugestao", "sugestão")
                    achados.append({"rotulo": lab, "texto": m.group(2), "id": (re.search(r"\bREV-\d+\b", m.group(2)) or [None])[0] if re.search(r"\bREV-\d+\b", m.group(2)) else None,
                                    "fechado": bool(re.search(r"resolvido em", m.group(2), re.I)), "origem": (re.search(r"origem:\s*([\w-]+)", m.group(2)) or [None, None])[1]})
            bullets_ruins = [l for l in rev.splitlines() if l.strip().startswith("- [") and not ACHADO_RX.match(l.strip())]
            for l in bullets_ruins:
                add("importante", "Revisor (staff)", l.strip()[:40], "Achado sem rótulo válido (bloqueador, alto, médio, sugestão, nit, pergunta ou elogio).", "Rótulo define o peso do achado no veredito.", None, " | ".join(S["rotulos"]))
            abertos = [x for x in achados if x["rotulo"] in S["rotulos_que_bloqueiam"] and not x["fechado"]]
            medios = [x for x in achados if x["rotulo"] == "médio" and not x["fechado"]]
            for x in achados:
                if x["rotulo"] in S["rotulos_que_bloqueiam"] and not x["id"]:
                    add("importante", "Revisor (staff)", x["texto"][:40], "Achado bloqueador ou alto sem identificador REV-NNN.", "Sem identificador o achado não se rastreia até a correção.", None, "REV-NNN")
                if x["rotulo"] in S["rotulos_que_bloqueiam"] and not re.search(r"correção:|correcao:", x["texto"], re.I):
                    add("importante", "Revisor (staff)", x["id"] or x["texto"][:40], "Achado bloqueador ou alto sem proposta de correção.", "Achado sem caminho para correção vira discussão sem fim.", None, "correção: <proposta concreta>")
            esperado = "REPROVADO" if abertos else ("APROVADO COM RESSALVAS" if medios else "APROVADO")
            if veredito in S["veredito"] and veredito != esperado:
                add("bloqueante", "Revisor (staff)", "veredito", f"O veredito é {veredito}, mas os achados abertos pedem {esperado} ({len(abertos)} bloqueador(es)/alto(s) e {len(medios)} médio(s) abertos).", "Veredito que contradiz os achados transmite aprovação que não existe.", None, esperado)
            naor = re.search(r"## Não revisado\s*\n(.*?)(\n## |\Z)", rev, re.S)
            if not naor or not naor.group(1).strip():
                add("bloqueante", "Revisor (staff)", "não revisado", "O relatório não diz o que não foi revisado (escreva ‘nenhum’ se for o caso).", "Revisão sem limites declarados parece completa e não é.", None, "lista ou 'nenhum'")
            tempo = float(meta(rev, "tempo_min") or 0)
            linhas = float(meta(rev, "linhas_revisadas") or 0)
            if tempo > 0 and linhas / tempo > L["linhas_por_minuto_max"]:
                add("importante", "Tech lead", "cadência", f"{linhas:.0f} linhas em {tempo:.0f} min ({linhas/tempo:.1f} por minuto). Revisão tão rápida tende a ser superficial.", "Estudos de revisão de código associam leitura rápida a menos defeitos encontrados.", None, f"até {L['linhas_por_minuto_max']} linhas por minuto")
            # retroalimentação: achados bloqueadores/altos com origem anterior exigem FAL
            ordem = S["fases_ordem"]
            fal_dir = root / "docs" / "retro" / "falhas"
            fal_txt = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in fal_dir.glob("FAL-*.md")) if fal_dir.exists() else ""
            for x in achados:
                if x["rotulo"] in S["rotulos_que_bloqueiam"] and x["origem"] in ordem and ordem.index(x["origem"]) < ordem.index(S["fase_revisao"]):
                    if not x["id"] or x["id"] not in fal_txt:
                        add("bloqueante", "Dono da fase de origem", x["id"] or x["texto"][:40], f"O achado {x['id'] or ''} tinha origem em {x['origem']} e não tem falha de retroalimentação.", "Defeito que chegou à revisão escapou de uma fase anterior: a regra dela precisa mudar.", None, "FAL-NNN citando o REV-NNN e ACAO-NNN na fase de origem")
            # evidência de execução
            if not (fdir / "evidence" / "execucao.md").exists():
                add("bloqueante", "Test execution", "execucao.md", "A revisão não tem evidência de execução dos testes.", "Revisão sem execução verificada não tem como garantir o comportamento.", None, "evidence/execucao.md (test-execution)")
    else:
        add("importante", "Revisor (staff)", "relatório", "Não foi informado relatório de revisão. Crie REVISAO-NNN a partir de templates/REVISAO.md.", "A revisão precisa de registro para ser auditável.")

    # 4. sugestões de correção: todo bloqueador e alto precisa de mudança concreta e testável
    if a.revisao and Path(a.revisao).exists():
        rev_t = Path(a.revisao).read_text(encoding="utf-8", errors="ignore")
        sug_p = fdir / "evidence" / "revisao" / f"sugestoes-{Path(a.revisao).stem}.md"
        sugs = sug_p.read_text(encoding="utf-8", errors="ignore") if sug_p.exists() else ""
        abertos_rev = []
        for l in rev_t.splitlines():
            m = ACHADO_RX.match(l.strip())
            if m and norm(m.group(1)).replace("medio", "médio").replace("sugestao", "sugestão") in S["rotulos_que_bloqueiam"] and not re.search(r"resolvido em", m.group(2), re.I):
                rid = re.search(r"\bREV-\d+\b", m.group(2))
                abertos_rev.append(rid.group(0) if rid else m.group(2)[:30])
        bloqueio_pre = [p for p in pre if p["rotulo"] in S["rotulos_que_bloqueiam"]]
        if (abertos_rev or bloqueio_pre) and not sug_p.exists():
            add("bloqueante", "Revisor (staff)", sug_p.name, "Há bloqueador ou alto sem arquivo de sugestões de correção.", "A revisão precisa dizer o que a feature-development deve mudar.", None, "evidence/revisao/sugestoes-REVISAO-NNN.md, uma linha por achado")
        for rid in abertos_rev:
            if rid not in sugs:
                add("bloqueante", "Revisor (staff)", rid, f"{rid} (bloqueador ou alto) não tem sugestão de correção.", "Achado sem mudança proposta não tem como ser implementado.", None, "- SUG-NNN | rotulo | local | mudança | testes | status")
        for p in bloqueio_pre:
            if p["local"] not in sugs:
                add("bloqueante", "Revisor (staff)", p["local"], f"Achado da pré-triagem ({p['rotulo']}) em {p['local']} sem sugestão de correção.", "Bloqueio detectado automaticamente precisa de mudança proposta.", None, "sugestão com o mesmo local")
        for l in sugs.splitlines():
            if not l.startswith("- SUG-"): continue
            sid = re.match(r"- (SUG-\d+)", l).group(1)
            mud = re.search(r"mudança:\s*([^|]*)", l)
            if not mud or not mud.group(1).strip() or re.search(r"<|a definir|descrever", mud.group(1), re.I):
                add("bloqueante", "Revisor (staff)", sid, f"{sid} não descreve a mudança concreta.", "Sugestão vaga não é implementável e vira discussão.", None, "o que muda, onde e como")
            if not re.search(r"testes:\s*[^|\s]", l) or re.search(r"testes:\s*(a definir)", l, re.I):
                add("importante", "Revisor (staff)", sid, f"{sid} não diz qual teste prova a correção.", "Correção sem teste não se confirma depois.", None, "testes: <caso que falha antes e passa depois>")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "REVISÃO INCONSISTENTE OU BLOQUEADA (há bloqueantes)" if cnt["bloqueante"] else ("REVISÃO COM RESSALVAS" if cnt["importante"] else "REVISÃO EM DIA")
    if a.json:
        print(json.dumps({"arquivos": len(files), "linhas": total, "pre_triagem": pre, "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Revisão de código — {fdir.name}", f"{len(files)} arquivos · {total} linhas · {len(pre)} achados da pré-triagem · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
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
