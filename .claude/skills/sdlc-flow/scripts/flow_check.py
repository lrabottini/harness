#!/usr/bin/env python3
"""Verificador do fluxo da feature (sdlc-flow): portões com evidência, ordem, decisões, riscos, retornos, WIP e fechamento.

Uso: flow_check.py --feature-dir docs/specs/<f> --root <raiz> [--today AAAA-MM-DD] [--all] [--json] [--max-blocking 5]
Código de saída 1 se houver bloqueante. Portões humanos (G1, G2, G7) exigem aprovador de papel real; o agente não aprova."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "flow-rules.json"
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
NAO_OK = re.compile(r"NÃO APROVADO|NAO APROVADO|NÃO COMPROVADA|INCONSISTENTE|BLOQUEADA|REPROVADO|NÃO APROVAD", re.I)
DEST = {"po": "PO / solicitante", "lider": "Tech lead", "arq": "Arquiteto / tech lead", "seg": "Segurança", "dpo": "DPO / privacidade", "fluxo": "Dono do fluxo (sdlc-flow)"}

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    S = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    fdir, root = Path(a.feature_dir), Path(a.root)
    hoje = datetime.strptime(a.today, "%Y-%m-%d").date()
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})

    # 1. matriz de portões a partir do STATUS
    st_p = fdir / "STATUS.md"
    status = {}
    if not st_p.exists():
        add("bloqueante", DEST["fluxo"], "STATUS.md", "Não há STATUS.md. Sem ele não há portão registrado.", "Fluxo sem registro não é auditável.", None, "modelo templates/STATUS.md")
    else:
        for l in st_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if len(cells) >= 5 and re.fullmatch(r"G\d+[b]?", cells[1]):
                status[cells[1]] = {"status": norm(cells[2]), "aprovador": cells[3], "data": cells[4]}
    portoes = S["portoes"]
    aprovados = [p["id"] for p in portoes if status.get(p["id"], {}).get("status", "").startswith("aprovad")]

    for p in portoes:
        st = status.get(p["id"])
        if not st or not st["status"].startswith("aprovad"): continue
        ap_ = st["aprovador"].strip()
        if p["humano"]:
            if not ap_ or norm(ap_) in S["aprovadores_invalidos"]:
                add("bloqueante", DEST["po"], p["id"], f"O portão {p['id']} é humano e o aprovador é ‘{ap_ or 'vazio'}’. Quem aprovou, de que papel?", "Portão humano aprovado por agente não é aprovação.", None, "papel real: PO, tech lead, arquiteto, DPO…")
        for ev in p["evidencia"]:
            alvo = fdir / ev
            if ev.endswith("/"):
                if not alvo.exists() or not any(alvo.glob("REVISAO-*.md")):
                    add("bloqueante", DEST["lider"], f"{p['id']}:{ev}", f"O portão {p['id']} está aprovado sem relatório em {ev}.", "Aprovação sem evidência é aprovação de palavra.", None, f"{ev}REVISAO-NNN.md")
                continue
            if not alvo.exists():
                add("bloqueante", DEST["lider"], f"{p['id']}:{ev}", f"O portão {p['id']} está aprovado sem a evidência {ev}.", "Evidência ausente impede verificar o que foi aprovado.", None, f"{ev} gerado pelo {p['verificador']}")
            elif ev.endswith(".md") and "evidence" in ev:
                t = alvo.read_text(encoding="utf-8", errors="ignore")
                m = re.search(r"veredito:\s*(.+)", t, re.I)
                if not m:
                    add("importante", DEST["lider"], f"{p['id']}:{ev}", f"A evidência {ev} não traz veredito do verificador.", "Sem veredito a evidência não diz se passou.", None, "veredito: <saída do verificador>")
                elif NAO_OK.search(m.group(1)):
                    add("bloqueante", DEST["lider"], f"{p['id']}:{ev}", f"O portão {p['id']} está aprovado, mas a evidência diz ‘{m.group(1).strip()[:50]}’.", "Aprovação contra evidência negativa é o erro que o portão existe para impedir.", None, "verificador verde ou correção antes da aprovação")

    # 2. ordem dos portões: não pular
    ids = [p["id"] for p in portoes]
    for i, p in enumerate(portoes):
        if p["id"] in aprovados:
            for ant in ids[:i]:
                if ant not in aprovados:
                    add("bloqueante", DEST["fluxo"], p["id"], f"{p['id']} está aprovado, mas {ant} não está. Qual decisão autorizou pular?", "Pular portão é o caminho mais comum para entregar sem evidência.", None, f"aprovar {ant} antes, ou registrar exceção com motivo")
                    break

    # 3. artefato de fase posterior sem portão anterior aprovado
    for i, p in enumerate(portoes):
        if p["id"] in aprovados: continue
        for depois in portoes[i + 1:]:
            if depois["artefato"] and (fdir / depois["artefato"]).exists():
                add("bloqueante", DEST["fluxo"], depois["artefato"], f"{depois['artefato']} existe, mas o portão {p['id']} ainda não está aprovado. O artefato saiu antes da decisão.", "Artefato de fase posterior sem portão anterior é trabalho sem decisão.", None, f"aprovar {p['id']} ou remover o artefato")
                break

    # 4. registro de decisões
    dec_p = fdir / "decisoes.md"
    decisoes = []
    if dec_p.exists():
        for l in dec_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not l.strip().startswith("- ") or l.count("|") < 4: continue
            cells = [c.strip() for c in l.strip()[2:].split("|")]
            decisoes.append({"data": cells[0], "tipo": norm(cells[1]), "alvo": cells[2], "texto": " | ".join(cells[3:])})
    for g in aprovados:
        if not any(d["tipo"] == "aprovacao" and d["alvo"] == g for d in decisoes):
            add("importante", DEST["fluxo"], g, f"O portão {g} não tem entrada de aprovação no registro de decisões.", "Decisão sem registro não é rastreável no retorno.", None, f"- AAAA-MM-DD | aprovacao | {g} | decisão | aprovador | motivo")
    for d in decisoes:
        if d["tipo"] == "retorno" and (not re.search(r"motivo:", d["texto"], re.I) or not re.search(r"para:", d["texto"], re.I)):
            add("bloqueante", DEST["lider"], d["alvo"], "Retorno de fase sem motivo ou sem fase de destino.", "Retorno sem motivo é volta silenciosa.", None, "motivo: ... | para: <fase>")
        if d["tipo"] == "divergencia" and re.search(r"status:\s*aberta", d["texto"], re.I):
            add("bloqueante", DEST["lider"], d["alvo"], "Divergência entre papéis ainda aberta.", "Divergência sem decisão trava a fase seguinte.", None, "escalado a: <papel> | resolução: <decisão>")
        if d["tipo"] == "divergencia" and not re.search(r"escalado a:", d["texto"], re.I):
            add("importante", DEST["lider"], d["alvo"], "Divergência registrada sem escalonamento.", "Divergência sem destinatário não avança.")

    # 5. riscos aceitos com dono e prazo
    riscos_p = fdir / "riscos.md"
    if riscos_p.exists():
        for l in riscos_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not re.match(r"^-\s*RISK-\d+", l.strip()): continue
            rid = re.match(r"^-\s*(RISK-\d+)", l.strip()).group(1)
            dono = re.search(r"dono:\s*([^|]+)", l, re.I)
            prazo = re.search(r"prazo:\s*(\d{4}-\d{2}-\d{2})", l, re.I)
            if not dono or not dono.group(1).strip():
                add("bloqueante", DEST["po"], rid, f"{rid} é risco aceito sem dono.", "Risco sem dono é risco que ninguém cobra.", None, "dono: <papel>")
            if not prazo:
                add("bloqueante", DEST["po"], rid, f"{rid} não tem prazo de reavaliação.", "Risco aceito sem prazo vira risco permanente.", None, "prazo: AAAA-MM-DD")
            elif datetime.strptime(prazo.group(1), "%Y-%m-%d").date() < hoje:
                add("bloqueante", DEST["po"], rid, f"{rid} venceu em {prazo.group(1)}. Reavalie ou feche.", "Risco vencido sem reavaliação é aceitação sem decisão.")

    # 6. mudanças abertas (CR e AR) depois da implementação
    adiantado = any(g in aprovados for g in ("G4", "G5", "G6", "G6b", "G7"))
    for pasta in ("changes",):
        for f in sorted((fdir / pasta).glob("*.md")) if (fdir / pasta).exists() else []:
            t = f.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"Status:\**\s*([^\n]+)", t)
            aberto = m and re.search(r"aberto|pendente", norm(m.group(1)))
            if aberto and adiantado:
                add("bloqueante", DEST["fluxo"], f.name, f"{f.name} está aberto e o fluxo já passou da implementação.", "Mudança pendente depois da implementação é desvio sem decisão.", None, "aceito | recusado | aceito com ressalva")

    # 7. WIP por etapa
    wip_p = root / "docs" / "flow" / "wip.json"
    if wip_p.exists():
        w = json.loads(wip_p.read_text(encoding="utf-8"))
        for etapa, n in w.get("atual", {}).items():
            lim = S["limites_wip"].get(etapa)
            if lim is not None and n > lim:
                add("importante", DEST["lider"], etapa, f"A etapa {etapa} tem {n} itens em andamento, acima do limite de {lim}.", "Trabalho parado em fila aumenta o lead time de todos.", None, f"reduzir para até {lim} antes de puxar nova demanda")

    # 8. fechamento
    if "G7" in aprovados:
        fech = fdir / "evidence" / "fechamento.md"
        if not fech.exists():
            add("bloqueante", DEST["fluxo"], "fechamento", "A entrega está aprovada sem o checklist de fechamento.", "Sem fechamento a retroalimentação e as lições se perdem.", None, "evidence/fechamento.md com todos os itens marcados")
        else:
            t = fech.read_text(encoding="utf-8", errors="ignore")
            for item in S["fechamento_itens"]:
                if not re.search(r"\[x\]\s*" + re.escape(item), t, re.I):
                    add("bloqueante", DEST["fluxo"], item[:40], f"Item de fechamento não marcado: {item}.", "A entrega não está encerrada enquanto o item estiver aberto.", None, "[x] " + item)

    # 9. lead time (DORA)
    if "G0" in status and "G7" in status and status["G0"]["data"] and status["G7"]["data"]:
        try:
            d0 = datetime.strptime(status["G0"]["data"], "%Y-%m-%d").date()
            d7 = datetime.strptime(status["G7"]["data"], "%Y-%m-%d").date()
            dias = (d7 - d0).days
            if dias > S["lead_time_alvo_dias"]:
                add("desejável", DEST["lider"], "lead time", f"Lead time de {dias} dias, acima da meta de {S['lead_time_alvo_dias']}.", "Lead time alto mostra onde o fluxo espera. Verifique a etapa com mais dias.", None, f"≤ {S['lead_time_alvo_dias']} dias")
        except ValueError:
            pass

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    estado = aprovados[-1] if aprovados else "sem portão aprovado"
    verdict = "FLUXO INCONSISTENTE (há bloqueantes)" if cnt["bloqueante"] else ("FLUXO COM PENDÊNCIAS" if cnt["importante"] else "FLUXO CONSISTENTE")
    if a.json:
        print(json.dumps({"ultimo_portao": estado, "aprovados": aprovados, "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Fluxo — {fdir.name}", f"último portão aprovado: {estado} · {len(aprovados)} portões aprovados · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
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
        print("\n".join(out))
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
