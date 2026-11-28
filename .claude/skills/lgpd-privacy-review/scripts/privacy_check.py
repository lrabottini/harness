#!/usr/bin/env python3
"""Checador de privacidade (lgpd-privacy-review). Confere o 06-lgpd.md, os testes de privacidade, os incidentes e,
opcionalmente, dado pessoal em logs do diff. Não dá parecer jurídico: transforma a LGPD em controles verificáveis.

Uso:
  privacy_check.py --feature-dir docs/specs/<f> --root <raiz> [--tests tests] [--diff-file mudanca.patch]
                   [--today AAAA-MM-DD] [--all] [--json] [--max-blocking 5]
Código de saída 1 se houver bloqueante. Gatilhos de RIPD, aprovação do DPO e comunicação à ANPD são decisões humanas:
o checador exige que estejam registradas, não decide por elas."""
import argparse, json, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "privacy-rules.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
PRV_RX = re.compile(r"\bPRV-[A-Z]{2,4}-\d{2,3}\b")
LOG_RX = re.compile(r"\b(logger|log|logging|_logger)\.\w+\(|console\.log\(|Console\.Write|System\.out\.print|\bprint\(", re.I)
FASES = ["requirements-analysis", "spec-writing", "solution-architecture", "test-scenarios", "test-implementation",
         "feature-development", "test-execution", "security-testing", "lgpd-privacy-review", "code-review", "product-technical-docs", "sdlc-flow"]

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()

def section(md, words):
    """Concatena todas as seções cujo título casa: um título repetido não esconde linhas."""
    out = []
    for p in re.split(r"(?m)^##\s+", md):
        head = p.split("\n", 1)[0]
        if any(w in norm(head) for w in words):
            out.append(p)
    return "\n".join(out)

def table(body):
    rows, header = [], None
    for l in body.splitlines():
        s = l.strip()
        if not s.startswith("|"): continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells): continue
        if header is None:
            header = [norm(c) for c in cells]; continue
        rows.append(dict(zip(header, cells)))
    return rows

def anos(txt):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(ano|anos|mes|meses|dia|dias|hora|horas)", norm(txt))
    if not m: return None
    n = float(m.group(1).replace(",", "."))
    return n * {"ano": 365, "anos": 365, "mes": 30, "meses": 30, "dia": 1, "dias": 1, "hora": 1 / 24, "horas": 1 / 24}[m.group(2)]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--tests", default="tests")
    ap.add_argument("--diff-file")
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    S = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    D = S["destinatarios"]
    fdir, root = Path(a.feature_dir), Path(a.root)
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})

    p06 = fdir / "06-lgpd.md"
    md = p06.read_text(encoding="utf-8") if p06.exists() else ""
    if not md:
        add("bloqueante", D["controle"], "06-lgpd.md", "Não há 06-lgpd.md. A feature trata dado pessoal?", "Sem inventário não há como verificar nenhum controle.", None, "modelo templates/06-lgpd.md")
    inv = table(section(md, ["inventario por campo"]))
    fluxos = table(section(md, ["fluxos"]))
    copias = table(section(md, ["copias"]))
    direitos = table(section(md, ["direitos do titular"]))
    consent = table(section(md, ["consentimento"]))
    decisoes = table(section(md, ["decisao automatizada"]))
    operadores = table(section(md, ["operadores"]))
    pseudo = table(section(md, ["pseudonimizacao"]))
    linddun = table(section(md, ["linddun"]))
    secao_inc = section(md, ["incidentes"])
    secao_ripd = section(md, ["ripd"])
    secao_dpo = section(md, ["dpo"])
    secao_reg = section(md, ["registro de atividades"])
    secao_larga = section(md, ["larga escala"])
    if md:
        for nome, txt in (("inventário por campo", section(md, ["inventario por campo"])), ("fluxos", section(md, ["fluxos"])), ("cópias", section(md, ["copias"])), ("direitos do titular", section(md, ["direitos do titular"])), ("incidentes", secao_inc), ("RIPD", secao_ripd), ("aprovação do DPO", secao_dpo), ("registro de atividades", secao_reg)):
            if not txt or len(re.sub(r"\s", "", txt)) < 10:
                add("bloqueante", D["controle"], nome, f"A seção ‘{nome}’ está ausente ou vazia no 06-lgpd.md.", "Sem essa seção o controle não pode ser verificado.")

    # 1. inventário: classe, finalidade, base legal, retenção
    campos = {}
    for r in inv:
        campo = r.get("campo", "")
        if not campo: continue
        classe = norm(r.get("classe", ""))
        base = norm(r.get("base legal", ""))
        campos[campo] = {"classe": classe, "base": base, "retencao": r.get("retencao", ""), "finalidade": r.get("finalidade", "")}
        if classe not in S["classes"]:
            add("bloqueante", D["spec"], campo, f"O campo {campo} não tem classe válida ({', '.join(S['classes'])}).", "Classe define controles; sem ela o campo não entra em nenhuma regra.", None, " | ".join(S["classes"]))
        if not campo or not r.get("finalidade"):
            add("bloqueante", D["controle"], campo, f"O campo {campo} não tem finalidade declarada.", "Finalidade específica limita o uso (art. 6º, I).")
        bases = S["bases_art11"] if classe == "sensivel" else S["bases_art7"]
        if not any(norm(b) in base for b in bases) and classe in S["classes"] and classe != "publico":
            add("bloqueante", D["base"], campo, f"A base legal de {campo} não está na lista da LGPD para a classe {classe}. Qual base, e qual o artigo?", "Tratamento sem base legal é tratamento irregular.", None, "base do art. 7º (ou art. 11 para sensível)")
        if classe in S["classes_que_exigem_dpo"] and "aprovad" not in norm(secao_dpo):
            add("bloqueante", D["base"], campo, f"{campo} é de classe {classe} e não há aprovação do DPO registrada.", "Dado sensível e de menor exigem revisão do DPO antes da implementação.", None, "DPO: aprovado em AAAA-MM-DD")
        if campo and not anos(r.get("retencao", "")) and r.get("retencao", "") in ("", "-"):
            add("bloqueante", D["controle"], campo, f"{campo} não tem retenção declarada.", "Sem prazo não há eliminação (art. 15 e 16).", None, "ex.: 5 anos após o cancelamento")

    # 2. fluxos e cópias: todo campo pessoal tem cópias mapeadas, com retenção não maior que a do campo
    copias_por = defaultdict(list)
    for c in copias:
        copias_por[c.get("campo", "")].append(c)
    for campo, info in campos.items():
        if info["classe"] in ("pessoal", "sensivel", "menor", "financeiro"):
            cs = copias_por.get(campo, [])
            if not cs:
                add("bloqueante", D["controle"], campo, f"{campo} não tem cópias mapeadas (base, log, backup, fila, terceiro…). Onde ele está?", "Retenção falha em cópia que ninguém mapeou.", None, "linha por cópia na seção Cópias")
            lim = anos(info["retencao"])
            for c in cs:
                tipo = norm(c.get("tipo de copia", c.get("tipo", "")))
                if tipo and tipo not in S["copias_tipos"]:
                    add("bloqueante", D["controle"], f"{campo}:{tipo}", f"Tipo de cópia ‘{tipo}’ não existe no modelo.", "Tipo fora do modelo não recebe controle.", None, " | ".join(S["copias_tipos"]))
                ret = anos(c.get("retencao", ""))
                if lim is not None and ret is not None and ret > lim:
                    add("bloqueante", D["controle"], f"{campo}:{tipo}", f"A cópia {tipo} de {campo} guarda por {c.get('retencao')}, mais que o prazo do campo ({info['retencao']}).", "Cópia que guarda mais que o campo mantém o dado depois do prazo.", None, "retenção ≤ prazo do campo")
                mec = c.get("mecanismo de eliminacao", c.get("mecanismo", ""))
                if not mec or mec in ("-", ""):
                    add("bloqueante", D["dev"], f"{campo}:{tipo}", f"A cópia {tipo} de {campo} não tem mecanismo de eliminação.", "Retenção sem rotina não é executada.", None, "job, rotina ou expiração configurada")
                tst = c.get("teste", "")
                if not PRV_RX.search(tst):
                    add("bloqueante", D["dev"], f"{campo}:{tipo}", f"A retenção da cópia {tipo} de {campo} não tem teste que a prova (PRV-RET-xxx).", "Retenção não testada é retenção presumida.", None, "PRV-RET-NNN no tests/privacidade/")
    if copias and any(norm(c.get("tipo de copia", c.get("tipo", ""))) in S["copias_com_operador"] for c in copias) and not operadores:
        add("bloqueante", D["juridico"], "operadores", "Há cópia com terceiro, modelo de IA ou exportação, e nenhum operador registrado.", "Operador sem contrato é tratamento sem controle contratual.", None, "linha por operador com contrato")

    for r in operadores:
        transf = norm(r.get("transferencia internacional", ""))
        mec = r.get("mecanismo art. 33", "").strip()
        if transf in ("sim", "s") and (not mec or mec in ("-", "n/a")):
            add("bloqueante", D["juridico"], r.get("operador", "operador"), f"{r.get('operador','operador')} recebe dado fora do país sem mecanismo do art. 33.", "Transferência internacional sem mecanismo é vedada.", None, "cláusula padrão, decisão de adequação ou consentimento específico")
        if not r.get("contrato") or norm(r.get("contrato", "")) not in ("sim", "s"):
            add("bloqueante", D["juridico"], r.get("operador", "operador"), f"{r.get('operador','operador')} não tem contrato de operador registrado.", "Operador sem contrato é tratamento sem controle contratual.", None, "contrato de operador com finalidade e subprocessadores")

    # 3. direitos do titular: capacidade e teste para cada um dos nove
    cobertos_dir = {norm(r.get("direito", "")): r for r in direitos}
    for direito in S["direitos_art18"]:
        r = next((v for k, v in cobertos_dir.items() if norm(direito)[:20] in k), None)
        if r is None:
            add("bloqueante", D["dev"], direito[:40], f"O direito ‘{direito}’ (art. 18) não está na matriz de direitos. A arquitetura atende?", "Titular que pede e o sistema não atende é violação direta.", None, "capacidade, endpoint ou processo, e teste PRV-DIR-NN")
            continue
        if norm(r.get("capacidade", "")) not in ("sim", "s"):
            if not r.get("justificativa"):
                add("bloqueante", D["juridico"], direito[:40], f"O direito ‘{direito}’ não é atendido e não há justificativa legal registrada.", "Negar direito exige fundamento, e o fundamento é do jurídico.", None, "justificativa com base no artigo aplicável")
        elif not PRV_RX.search(r.get("teste", "")):
            add("bloqueante", D["dev"], direito[:40], f"O direito ‘{direito}’ não tem teste PRV-DIR-NN.", "Direito sem teste não se sabe se funciona.")

    # 4. consentimento com prova
    finalidades_consent = [campo for campo, info in campos.items() if "consentimento" in info["base"]]
    if finalidades_consent and not consent:
        add("bloqueante", D["base"], ", ".join(finalidades_consent), "Há tratamento com base em consentimento e não há registro de consentimento.", "Consentimento sem prova não é válido.", None, "versão do texto, canal, prova, revogação")
    for r in consent:
        for k in ("versao do texto", "canal", "prova", "revogacao"):
            if not r.get(k):
                add("bloqueante", D["dev"], r.get("finalidade", "consentimento"), f"O consentimento sem ‘{k}’.", "Consentimento só vale com prova e com revogação possível.")

    # 5. decisão automatizada
    for r in decisoes:
        if norm(r.get("revisao humana", "")) not in ("sim", "s"):
            add("bloqueante", D["base"], r.get("decisao", "decisão"), "Decisão automatizada sem revisão humana.", "Art. 20: o titular pode pedir revisão de decisão automatizada que o afeta.", None, "revisão humana: sim, com caminho")
        if not r.get("criterios informados"):
            add("bloqueante", D["controle"], r.get("decisao", "decisão"), "Decisão automatizada sem critérios informados ao titular.", "Art. 20 exige informação sobre critérios e procedimentos.")

    # 6. pseudonimização e anonimização com critério
    for r in pseudo:
        tipo = norm(r.get("tipo", ""))
        rev = norm(r.get("reversivel", ""))
        if tipo.startswith("anon") and rev in ("sim", "s"):
            add("bloqueante", D["controle"], r.get("campo", ""), f"{r.get('campo','')} é declarado anonimizado, mas é reversível. Isso é pseudonimização, e continua sendo dado pessoal.", "Anonimização reversível não sai do escopo da LGPD.", None, "pseudonimização, com a classe pessoal mantida")
        if tipo.startswith("anon") and not PRV_RX.search(r.get("teste", "")):
            add("bloqueante", D["dev"], r.get("campo", ""), f"A anonimização de {r.get('campo','')} não tem teste de reidentificação.", "Sem teste, a anonimização é afirmação.", None, "PRV-ANO-NNN")

    # 7. LINDDUN: cada ameaça com controle e teste
    for r in linddun:
        if not r.get("controle"):
            add("bloqueante", D["controle"], r.get("id", "LINDDUN"), "Ameaça de privacidade sem controle.", "Ameaça sem controle é risco aceito sem dono.")
        if not PRV_RX.search(r.get("teste", "")):
            add("bloqueante", D["dev"], r.get("id", "LINDDUN"), "Ameaça de privacidade sem teste PRV-xxx.", "Controle sem teste não se prova.")

    # 8. RIPD: gatilhos objetivos
    gatilhos = []
    if any(i["classe"] == "sensivel" for i in campos.values()): gatilhos.append("dado sensível")
    if any(i["classe"] == "menor" for i in campos.values()): gatilhos.append("dado de menor")
    if decisoes: gatilhos.append("decisão automatizada")
    if any("modelo" in norm(c.get("tipo de copia", c.get("tipo", ""))) for c in copias): gatilhos.append("modelo de IA")
    if "sim" in norm(secao_larga): gatilhos.append("larga escala")
    ripd_ok = bool(re.search(r"RIPD[^\n]*:\s*(sim|n[aã]o)", secao_ripd, re.I))
    if gatilhos and not re.search(r"concluido\s*:\s*sim|concluído\s*:\s*sim", norm(secao_ripd)):
        add("bloqueante", D["base"], "RIPD", f"Gatilho de RIPD presente ({', '.join(gatilhos)}) e o RIPD não está concluído.", "ISO/IEC 29134: alto risco exige avaliação de impacto antes do tratamento.", None, "RIPD concluído: sim, com link")
    if not ripd_ok and md:
        add("importante", D["base"], "RIPD", "A seção RIPD não declara se é necessário (sim ou não) com o motivo.", "Decisão de não fazer RIPD também precisa de registro.", None, "RIPD necessário: sim | não, motivo")

    # 9. evidências em testes e dados de teste
    tdir = root / a.tests
    cobertos = set()
    if tdir.exists():
        for f in tdir.rglob("*"):
            if f.is_file() and f.suffix in (".py", ".cs", ".java", ".ts", ".js", ".go", ".kt", ".md"):
                txt = f.read_text(encoding="utf-8", errors="ignore")
                cobertos |= set(PRV_RX.findall(txt))
                try:
                    sys.path.insert(0, str(HERE.parents[2] / "hooks"))
                    from scanner import scan_text
                    for lvl, cat, ln, _ in scan_text(txt):
                        if lvl == "high":
                            add("bloqueante", D["base"], f"{f.relative_to(root).as_posix()}:{ln}", f"O teste contém {cat} (linha {ln}). Use massa sintética.", "Dado real em teste viola a LGPD e vai para o log do CI.")
                except Exception:
                    pass
    for campo, cs in copias_por.items():
        for c in cs:
            for pid in PRV_RX.findall(c.get("teste", "")):
                if pid not in cobertos:
                    add("importante", D["dev"], pid, f"{pid} é citado, mas não existe em {a.tests}. O teste foi escrito?", "Teste citado e não implementado não prova o controle.")

    # 10. log com dado pessoal no diff
    if a.diff_file:
        pessoais = [c for c, i in campos.items() if i["classe"] in S["classes_proibidas_em_log"]]
        cur = None
        for l in Path(a.diff_file).read_text(encoding="utf-8", errors="ignore").splitlines():
            if l.startswith("+++ "): cur = l[4:].strip().removeprefix("b/")
            elif l.startswith("+") and not l.startswith("+++") and LOG_RX.search(l):
                for campo in pessoais:
                    if re.search(rf"\b{re.escape(campo)}\b", l):
                        cls = campos[campo]["classe"]
                        sev = "bloqueante" if cls in ("sensivel", "menor") else "importante"
                        add(sev, D["dev"], f"{cur}", f"{cur} registra ‘{campo}’ ({cls}) em log.", "Log é cópia de dado: retenção e acesso passam a valer para ele.", None, "ID opaco ou máscara")

    # 11. incidentes: comunicação e retroalimentação
    inc_dir = root / "docs" / "privacidade" / "incidentes"
    fal_dir = root / "docs" / "retro" / "falhas"
    if inc_dir.exists():
        for f in sorted(inc_dir.glob("INC-*.md")):
            t = kv_text = f.read_text(encoding="utf-8", errors="ignore")
            iid = f.stem
            origem = re.search(r"origem:\s*(\S+)", t)
            detect = re.search(r"detectada:\s*(\S+)", t)
            status = re.search(r"status:\s*(\S+)", t)
            anpd = re.search(r"anpd:\s*([^\n]+)", t, re.I)
            if status and status.group(1).lower() in ("aberto", "aberta"):
                if not anpd or not anpd.group(1).strip():
                    add("bloqueante", D["base"], iid, f"{iid} está aberto e sem decisão sobre comunicação à ANPD.", "Decisão de comunicação é do DPO e precisa estar registrada no prazo.", None, "anpd: comunicada em AAAA-MM-DD | não necessária, motivo")
            if origem and detect and origem.group(1) in FASES and detect.group(1) in FASES and FASES.index(origem.group(1)) < FASES.index(detect.group(1)):
                fal_ok = fal_dir.exists() and any(iid in x.read_text(encoding="utf-8", errors="ignore") for x in fal_dir.glob("FAL-*.md"))
                if not fal_ok:
                    add("bloqueante", D["controle"], iid, f"{iid} escapou de {origem.group(1)} para {detect.group(1)} e não tem falha de retroalimentação.", "Incidente de privacidade que escapou repete-se se a regra da fase não muda.", None, "FAL-NNN e ACAO-NNN citando o incidente")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "G6 PRIVACIDADE NÃO APROVADO (há bloqueantes)" if cnt["bloqueante"] else ("G6 PRIVACIDADE APROVÁVEL COM RESSALVAS" if cnt["importante"] else "G6 PRIVACIDADE OK")
    if a.json:
        print(json.dumps({"campos": len(campos), "copias": len(copias), "direitos": len(direitos), "ripd_gatilhos": gatilhos, "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Privacidade — {fdir.name}", f"{len(campos)} campos · {len(copias)} cópias · {len(direitos)} direitos · gatilhos RIPD: {', '.join(gatilhos) or 'nenhum'} · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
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
