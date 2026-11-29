#!/usr/bin/env python3
"""Verificador de incidentes: registro, ordem do tempo, postmortem sem culpa, ações, privacidade, escapes e emergência.

Uso: incident_check.py --root . [--today AAAA-MM-DD] [--all] [--json] [--metricas]
Código de saída 1 se houver bloqueante. Decisões humanas (severidade, comunicação à ANPD, aprovação do postmortem)
não são tomadas aqui: o verificador exige que estejam registradas."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, statistics, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = json.loads((HERE.parent / "schema" / "incident-rules.json").read_text(encoding="utf-8"))
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
FASES = ["requirements-analysis", "spec-writing", "solution-architecture", "test-scenarios", "test-implementation", "feature-development",
         "test-execution", "security-testing", "lgpd-privacy-review", "code-review", "product-technical-docs", "sdlc-flow", "harness-feedback", "incident-response"]
DT = "%Y-%m-%dT%H:%M"

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()

def cabecalho(texto):
    corpo = re.split(r"(?m)^##\s", texto, 1)[0]
    d = {}
    for l in corpo.splitlines():
        m = re.match(r"^\s*-\s*([a-z_]+)\s*:\s*(.*)$", l)
        if m and m.group(1) not in d: d[m.group(1)] = m.group(2).strip()
    return d

def secoes(texto, nivel="##"):
    out = {}
    for p in re.split(rf"(?m)^{nivel}\s+", texto)[1:]:
        h, _, corpo = p.partition("\n"); out[norm(h)] = out.get(norm(h), "") + corpo
    return out

def tabela(txt):
    rows, cab = [], None
    for l in txt.splitlines():
        s = l.strip()
        if not s.startswith("|"): continue
        c = [x.strip() for x in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", x) or not x for x in c): continue
        if cab is None: cab = [norm(x) for x in c]; continue
        rows.append(dict(zip(cab, c)))
    return rows

def dt(v):
    try: return datetime.strptime(v, DT)
    except (ValueError, TypeError): return None

def dia_util_depois(d, n):
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5: n -= 1
    return d

def sensiveis(texto):
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        return sorted({c for lvl, c, ln, _ in scan_text(texto) if lvl == "high"})
    except Exception:
        return []

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="."); ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--metricas", action="store_true"); ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    root = Path(a.root); hoje = datetime.strptime(a.today, "%Y-%m-%d").date()
    agora = datetime.combine(hoje, datetime.max.time())
    pasta = root / "docs" / "incidentes"
    arqs = sorted(pasta.glob("INC-*.md")) if pasta.exists() else []
    gaps, dados = [], []
    def add(p, d, item, q, why, fmt=None): gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "formato": fmt})
    CMD, DPO, DONO, SEG, TL = "Comandante do incidente", "DPO / privacidade", "Dono do serviço", "Segurança", "Tech lead"

    for f in arqs:
        iid = f.stem; texto = f.read_text(encoding="utf-8", errors="ignore")
        h = cabecalho(texto); sec = secoes(texto)
        sev, st = h.get("severidade", ""), h.get("status", "")
        fechado = st == "fechado"
        def grave(msg_item, q, why, dest, fmt=None, quando_fechado=True):
            """bloqueante quando o incidente está fechado (ou quando quando_fechado=False); importante antes disso."""
            add("bloqueante" if (fechado or not quando_fechado) else "importante", dest, f"{iid}.{msg_item}", q, why, fmt)
        for k in ("severidade", "classe", "status", "servico", "comandante", "impacto", "dados_pessoais", "inicio", "deteccao", "detectada_por"):
            if not h.get(k): add("bloqueante", CMD, f"{iid}.{k}", f"{iid} não tem o campo ‘{k}’.", "Sem esse campo o incidente não pode ser classificado, medido nem auditado.")
        if sev and sev not in RULES["severidades"]: add("bloqueante", CMD, f"{iid}.severidade", f"Severidade ‘{sev}’ inválida.", "Severidade define prazos e obrigações.", " | ".join(RULES["severidades"]))
        if h.get("classe") and h["classe"] not in RULES["classes"]: add("bloqueante", CMD, f"{iid}.classe", f"Classe ‘{h['classe']}’ inválida.", "Classe define quem é acionado.", " | ".join(RULES["classes"]))
        if st and st not in RULES["status"]: add("bloqueante", CMD, f"{iid}.status", f"Status ‘{st}’ inválido.", "Status define o que o incidente exige.", " | ".join(RULES["status"]))
        if h.get("detectada_por") and h["detectada_por"] not in RULES["detectada_por"]: add("bloqueante", CMD, f"{iid}.detectada_por", f"detectada_por ‘{h['detectada_por']}’ inválido.", "Como o incidente foi detectado mede a qualidade do monitoramento.", " | ".join(RULES["detectada_por"]))
        t = {k: dt(h.get(k)) for k in ("inicio", "deteccao", "mitigacao", "resolucao")}
        for k in ("inicio", "deteccao", "mitigacao", "resolucao"):
            if h.get(k) and t[k] is None: add("bloqueante", CMD, f"{iid}.{k}", f"{iid}: data ‘{h[k]}’ inválida (use AAAA-MM-DDTHH:MM).", "Sem data válida não há métrica de detecção e restauração.")
        ordem = [(k, t[k]) for k in ("inicio", "deteccao", "mitigacao", "resolucao") if t[k]]
        for (k1, v1), (k2, v2) in zip(ordem, ordem[1:]):
            if v2 < v1: add("bloqueante", CMD, f"{iid}.{k2}", f"{iid}: {k2} ({h[k2]}) é anterior a {k1} ({h[k1]}).", "Linha do tempo invertida contamina as métricas e a análise.")
        if st in ("mitigado", "resolvido", "fechado") and not (h.get("mitigacao") and h.get("acao_mitigacao")): add("bloqueante", CMD, f"{iid}.mitigacao", f"{iid} está {st}, sem horário e ação de mitigação.", "Mitigação é o fato que encerra o impacto; sem ela o tempo de restauração não existe.")
        if st in ("resolvido", "fechado") and not (h.get("resolucao") and h.get("causa_resumo")): add("bloqueante", DONO, f"{iid}.resolucao", f"{iid} está {st}, sem horário de resolução e resumo da causa.", "Resolução sem causa não gera aprendizado.")
        # postmortem
        pm = sec.get("postmortem", "")
        pm_txt = re.sub(r"<!--.*?-->", "", pm, flags=re.S).strip()
        pm_existe = len(pm_txt) > 80
        prazo_pm = RULES["postmortem_dias"].get(sev)
        if prazo_pm and st in ("resolvido", "fechado"):
            if not pm_existe:
                res = t["resolucao"].date() if t["resolucao"] else None
                if fechado: add("bloqueante", CMD, f"{iid}.postmortem", f"{iid} ({sev}) está fechado sem postmortem.", "SEV1 e SEV2 exigem postmortem antes de fechar: é o que transforma o incidente em melhoria.")
                elif res and hoje > res + timedelta(days=prazo_pm): add("importante", CMD, f"{iid}.postmortem", f"{iid} ({sev}): o prazo do postmortem ({prazo_pm} dias após a resolução) venceu em {res + timedelta(days=prazo_pm)}.", "Postmortem tarde perde os detalhes e a atenção.")
        if pm_existe:
            subs = secoes(pm, "###")
            for s_nome in RULES["postmortem_secoes"]:
                corpo = subs.get(norm(s_nome), "")
                if len(corpo.strip()) < 20: grave(f"pm.{norm(s_nome)[:14]}", f"O postmortem de {iid} não tem a seção ‘{s_nome}’ preenchida.", "O postmortem só ensina se tiver impacto, causa, o que funcionou, o que falhou e ações.", CMD)
            acoes = tabela(subs.get("acoes", ""))
            if prazo_pm and not acoes: grave("pm.acoes", f"O postmortem de {iid} não tem ações.", "Postmortem sem ação é relato; só ação corrige.", CMD)
            for r in acoes:
                if not r.get("dono") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r.get("prazo", "")): add("bloqueante", CMD, f"{iid}.{r.get('id', 'acao')}", f"A ação ‘{r.get('acao', '')[:40]}’ não tem dono ou prazo (AAAA-MM-DD).", "Ação sem dono e prazo não é executada.")
                if r.get("tipo") and r["tipo"] not in RULES["tipos_acao"]: add("bloqueante", CMD, f"{iid}.{r.get('id', 'acao')}", f"Tipo de ação ‘{r['tipo']}’ inválido.", "O tipo mostra se a ação previne, detecta ou mitiga.", " | ".join(RULES["tipos_acao"]))
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r.get("prazo", "")) and norm(r.get("status", "")) not in ("feita", "concluida", "cancelada") and datetime.strptime(r["prazo"], "%Y-%m-%d").date() < hoje:
                    add("importante", DONO, f"{iid}.{r.get('id', 'acao')}", f"A ação ‘{r.get('acao', '')[:40]}’ venceu em {r['prazo']} e não está feita.", "Ação vencida é o incidente seguinte esperando.")
            if prazo_pm and acoes and not any(r.get("tipo") == "prevenir" for r in acoes): grave("pm.prevenir", f"O postmortem de {iid} não tem nenhuma ação do tipo ‘prevenir’.", "Só detectar e mitigar deixa a causa no sistema.", CMD)
            for termo in RULES["termos_de_culpa"]:
                if re.search(rf"\b{re.escape(termo)}\b", norm(pm_txt)): add("importante", CMD, f"{iid}.culpa", f"O postmortem usa linguagem de culpa (‘{termo}’). Descreva o que no sistema permitiu a falha.", "Postmortem com culpa ensina a esconder: a próxima falha será relatada tarde ou nunca."); break
            if re.search(r"erro humano|falha humana", norm(subs.get("causa raiz e fatores contribuintes", ""))): add("importante", CMD, f"{iid}.erro_humano", f"A causa raiz de {iid} cita erro humano. O que no sistema tornou esse erro possível e não detectado?", "Erro humano é o ponto de partida da investigação, e não a causa raiz.")
            if prazo_pm and len(tabela(sec.get("linha do tempo", ""))) < RULES["timeline_min_linhas"].get(sev, 0): grave("timeline", f"A linha do tempo de {iid} tem poucas linhas para {sev}.", "Sem linha do tempo não se reconstrói o que aconteceu nem se mede a resposta.", CMD)
        # comunicações
        if sev in ("SEV1", "SEV2") and not tabela(sec.get("comunicacoes", "")): grave("comunicacao", f"{iid} ({sev}) não registra nenhuma comunicação.", "Incidente grave sem comunicação registrada deixa clientes e equipes decidindo no escuro.", CMD)
        # privacidade
        if h.get("dados_pessoais") == "sim":
            if not h.get("dpo_informado_em") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", h["dpo_informado_em"]): add("bloqueante", DPO, f"{iid}.dpo", f"{iid} envolve dado pessoal e não registra quando o DPO foi informado (AAAA-MM-DD).", "O DPO precisa ser informado no mesmo dia da triagem; a decisão de comunicar é dele.")
            an = norm(h.get("anpd", ""))
            if not an: add("bloqueante", DPO, f"{iid}.anpd", f"{iid} envolve dado pessoal e não registra a decisão sobre a comunicação à ANPD.", "A decisão é do DPO e do jurídico, e precisa estar registrada.", "comunicada em AAAA-MM-DD | não necessária — motivo | em avaliação até AAAA-MM-DD")
            else:
                m_av = re.match(r"em avaliacao ate (\d{4}-\d{2}-\d{2})", an)
                if m_av:
                    if fechado: add("bloqueante", DPO, f"{iid}.anpd", f"{iid} está fechado com a decisão ainda ‘em avaliação’.", "Não se fecha incidente com dado pessoal sem a decisão tomada.")
                    elif datetime.strptime(m_av.group(1), "%Y-%m-%d").date() < hoje: add("bloqueante", DPO, f"{iid}.anpd", f"A avaliação do DPO sobre {iid} venceu em {m_av.group(1)} sem decisão.", "Avaliação sem prazo cumprido é decisão adiada sem dono.")
                elif not (re.match(r"comunicada em \d{4}-\d{2}-\d{2}", an) or (an.startswith("nao necessaria") and len(an) > 25)): add("bloqueante", DPO, f"{iid}.anpd", f"A decisão de {iid} (‘{h['anpd'][:30]}’) não segue o formato.", "Decisão sem data ou sem motivo não se audita.", "comunicada em AAAA-MM-DD | não necessária — motivo | em avaliação até AAAA-MM-DD")
            if not h.get("titulares"): add("importante", DPO, f"{iid}.titulares", f"{iid} não registra a situação dos titulares (comunicados ou não aplicável, com motivo).", "A comunicação aos titulares faz parte da decisão do art. 48.")
        # segurança
        if h.get("classe") in ("seguranca", "privacidade"):
            v = h.get("vuln", "")
            if not v: add("importante", SEG, f"{iid}.vuln", f"{iid} é de {h['classe']} e não aponta a VULN relacionada (VULN-NNN) nem diz ‘nenhuma — motivo’.", "Incidente de segurança tem vulnerabilidade associada, ou a ausência precisa ser dita.")
            elif re.fullmatch(r"VULN-\d+", v) and not (root / "docs" / "security" / "vulns" / f"{v}.md").exists(): add("importante", SEG, f"{iid}.vuln", f"{iid} cita {v}, que não existe em docs/security/vulns/.", "Referência quebrada impede acompanhar a correção.")
        # escape e retroalimentação
        org = h.get("origem", "")
        if st in ("resolvido", "fechado"):
            if not org: grave("origem", f"{iid} não informa a fase de origem (ou ‘externa’ ou ‘indeterminada’).", "Sem origem não há retroalimentação para a fase que deixou passar.", CMD, " | ".join(FASES + RULES["origens_nao_fase"]))
            elif org in FASES:
                fal = h.get("fal", "")
                if not re.fullmatch(r"FAL-\d+", fal) or not (root / "docs" / "retro" / "falhas" / f"{fal}.md").exists(): grave("fal", f"{iid} escapou de {org} e não tem falha de retroalimentação existente (campo ‘fal’).", "Incidente que escapou de uma fase se repete se a regra da fase não mudar.", TL, "FAL-NNN e ACAO-NNN na fase de origem")
            elif org not in RULES["origens_nao_fase"]: add("bloqueante", CMD, f"{iid}.origem", f"Origem ‘{org}’ inválida.", "Origem precisa ser uma skill do harness, externa ou indeterminada.")
        # mudança emergencial
        if h.get("mudanca_emergencial") == "sim":
            if not h.get("correcao"): add("bloqueante", DONO, f"{iid}.correcao", f"{iid} usou mudança emergencial sem registrar a correção (branch, PR ou commit).", "Mudança emergencial sem registro é mudança sem rastro.")
            rev = h.get("revisao_posterior_em", "")
            if t["resolucao"]:
                limite = dia_util_depois(t["resolucao"].date(), RULES["revisao_posterior_dias_uteis"])
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", rev):
                    if fechado: add("bloqueante", TL, f"{iid}.revisao", f"{iid} foi corrigido por mudança emergencial e está fechado sem revisão posterior.", "A mudança emergencial pula etapas; a revisão posterior é o que paga essa dívida.")
                    elif hoje > limite: add("importante", TL, f"{iid}.revisao", f"A revisão posterior da correção de {iid} venceu em {limite}.", f"Revisão posterior em até {RULES['revisao_posterior_dias_uteis']} dia útil.")
        # idade
        if sev in RULES["aberto_max_horas"] and st == "aberto" and t["deteccao"] and (agora - t["deteccao"]).total_seconds() / 3600 > RULES["aberto_max_horas"][sev]: add("importante", CMD, f"{iid}.aberto", f"{iid} ({sev}) está aberto há mais de {RULES['aberto_max_horas'][sev]} horas. Precisa escalar?", "Incidente grave longo demais pede reforço ou troca de comando.")
        if st == "mitigado" and t["mitigacao"] and (agora - t["mitigacao"]).days > RULES["mitigado_max_dias"]: add("importante", DONO, f"{iid}.mitigado", f"{iid} está mitigado há mais de {RULES['mitigado_max_dias']} dias sem resolução.", "Mitigação é paliativo: a causa continua lá.")
        if (ach := sensiveis(texto)): add("bloqueante", SEG, f"{iid}.sensivel", f"{iid} contém {', '.join(ach)}. Remova o valor do arquivo (e do histórico, se já foi commitado).", "O registro é versionado e lido por todo o time.")
        dados.append({"id": iid, "sev": sev, "classe": h.get("classe"), "t": t, "por": h.get("detectada_por"), "st": st})

    if a.metricas:
        print("# Métricas de incidentes (medianas; médias enganam em distribuições assimétricas)\n")
        print("| severidade | incidentes | detecção (início→detecção) | restauração (início→mitigação) | detectados por monitoramento |"); print("|---|---|---|---|---|")
        for sv in RULES["severidades"]:
            ds = [d for d in dados if d["sev"] == sv]
            if not ds: continue
            mttd = [(d["t"]["deteccao"] - d["t"]["inicio"]).total_seconds() / 60 for d in ds if d["t"]["inicio"] and d["t"]["deteccao"]]
            mttr = [(d["t"]["mitigacao"] - d["t"]["inicio"]).total_seconds() / 60 for d in ds if d["t"]["inicio"] and d["t"]["mitigacao"]]
            mon = sum(1 for d in ds if d["por"] == "monitoramento")
            f = lambda v: f"{statistics.median(v):.0f} min" if v else "-"
            print(f"| {sv} | {len(ds)} | {f(mttd)} | {f(mttr)} | {mon}/{len(ds)} |")
        print("\nAs definições de ‘restauração’ variam entre organizações; aqui é do início do impacto até a mitigação. Não use estas métricas para avaliar pessoas.")
        return
    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "INCIDENTES INCONSISTENTES (há bloqueantes)" if cnt["bloqueante"] else ("INCIDENTES COM PENDÊNCIAS" if cnt["importante"] else "INCIDENTES EM DIA")
    if a.json: print(json.dumps({"incidentes": len(arqs), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Incidentes em {root}", f"{len(arqs)} incidentes · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
        rodada = gaps if a.all else ([g for g in gaps if g["prioridade"] == "bloqueante"][:a.max_blocking] or [g for g in gaps if g["prioridade"] == "importante"][:a.max_blocking])
        by = defaultdict(list)
        for g in rodada: by[g["destinatario"]].append(g)
        for dest, items in by.items():
            out.append(f"\n### Para: {dest}")
            for g in items:
                out.append(f"**{g['id']} [{g['prioridade']}] {g['item']}** {g['pergunta']}"); out.append(f"- Por que importa: {g['por_que']}")
                if g["formato"]: out.append(f"- Formato: {g['formato']}")
        print("\n".join(out))
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
