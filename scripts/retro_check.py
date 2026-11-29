#!/usr/bin/env python3
"""Checa o registro de falhas e ações (retroalimentação).

Uso:
  retro_check.py --root . [--feature <nome>] [--today AAAA-MM-DD] [--all] [--json]
Confere: campos das FAL e ACAO; fases válidas; ação para toda falha; ação implementada com teste de
regressão e entrada no histórico da skill alvo; falha alta aberta bloqueando a feature; recorrência sem ação.
Código de saída 1 se houver bloqueante."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

PHASES = ["requirements-analysis", "spec-writing", "solution-architecture", "test-scenarios",
          "test-implementation", "feature-development", "test-execution", "security-testing",
          "lgpd-privacy-review", "code-review", "product-technical-docs", "sdlc-flow", "harness-feedback", "incident-response"]
TIPOS = {"requisito", "especificacao", "arquitetura", "cenario", "teste", "codigo", "execucao", "seguranca", "privacidade", "processo", "ferramenta"}
MUDANCAS = {"regra", "metodo", "conhecimento", "processo", "template", "ferramenta"}
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
D = {"harness": "Dono do harness", "alvo": "Dono da skill alvo", "po": "PO / solicitante", "lider": "Tech lead"}

def kv(path):
    out = {}
    for l in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"^\s*-?\s*([a-z_]+)\s*:\s*(.*)$", l)
        if m and m.group(1) not in out: out[m.group(1)] = m.group(2).strip()
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--feature")
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    root = Path(a.root)
    today = datetime.strptime(a.today, "%Y-%m-%d").date()
    fal_dir, acao_dir = root / "docs" / "retro" / "falhas", root / "docs" / "retro" / "acoes"
    fals = {p.stem: kv(p) for p in sorted(fal_dir.glob("FAL-*.md"))} if fal_dir.exists() else {}
    acoes = {p.stem: kv(p) for p in sorted(acao_dir.glob("ACAO-*.md"))} if acao_dir.exists() else {}
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})

    if not fals:
        add("importante", D["harness"], "docs/retro/falhas", "Não há falhas registradas. O processo não encontrou nenhuma, ou elas não estão sendo registradas?", "Registro vazio em projeto em uso indica falha de registro, não de qualidade.")

    for fid, f in fals.items():
        for k in ("data", "feature", "origem", "detectada", "tipo", "severidade", "status", "descricao", "evidencia", "causa_raiz", "gap_do_processo", "correcao_imediata", "acao"):
            if not f.get(k):
                add("bloqueante", D["lider"], f"{fid}.{k}", f"{fid} não tem o campo ‘{k}’.", "Falha sem esse campo não pode ser usada para revisar a fase.")
        if f.get("origem") and f["origem"] not in PHASES:
            add("bloqueante", D["lider"], f"{fid}.origem", f"A origem ‘{f['origem']}’ não é uma fase válida.", "Origem fora do conjunto impede saber qual skill revisar.", None, " | ".join(PHASES))
        if f.get("detectada") and f["detectada"] not in PHASES:
            add("bloqueante", D["lider"], f"{fid}.detectada", f"A fase de detecção ‘{f['detectada']}’ não é válida.", "Sem a fase de detecção não se mede o escape.", None, " | ".join(PHASES))
        if f.get("tipo") and f["tipo"] not in TIPOS:
            add("bloqueante", D["lider"], f"{fid}.tipo", f"O tipo ‘{f['tipo']}’ não existe.", "Tipo fora do conjunto impede detectar recorrência.", None, " | ".join(sorted(TIPOS)))
        if f.get("severidade") not in ("alta", "media", "baixa"):
            add("bloqueante", D["lider"], f"{fid}.severidade", "Severidade deve ser alta, media ou baixa.", "Severidade define o bloqueio.")
        if f.get("origem") in PHASES and f.get("detectada") in PHASES and PHASES.index(f["detectada"]) > PHASES.index(f["origem"]):
            if not f.get("acao") or f["acao"].startswith("nenhuma"):
                if f.get("severidade") != "baixa":
                    add("bloqueante", D["alvo"], fid, f"{fid} escapou de {f['origem']} para {f['detectada']} e não tem ação. O que {f['origem']} muda?", "Escape sem ação repete a falha na próxima feature.", None, "ACAO-NNN na skill de origem")
        if f.get("acao", "").startswith("nenhuma") and not f.get("justificativa"):
            add("bloqueante", D["lider"], fid, f"{fid} não tem ação e não tem justificativa.", "Dispensa de ação sem motivo é falha de processo.")
        for aid in [x.strip() for x in f.get("acao", "").split(",") if x.strip().startswith("ACAO")]:
            if aid not in acoes:
                add("bloqueante", D["lider"], fid, f"{fid} aponta para {aid}, que não existe.", "Referência quebrada impede rastrear a correção.")
        if a.feature and f.get("feature") == a.feature and f.get("severidade") == "alta" and f.get("status") != "tratada":
            add("bloqueante", D["po"], fid, f"{fid} (severidade alta) está aberta nesta feature. A entrega fica bloqueada até tratá-la.", "Falha alta sem tratamento não pode ser entregue.", None, "status: tratada, com ação implementada ou rejeitada com motivo")

    for aid, ac in acoes.items():
        for k in ("falhas", "skill_alvo", "tipo_mudanca", "descricao", "arquivo_alvo", "status", "data_abertura"):
            if not ac.get(k):
                add("bloqueante", D["alvo"], f"{aid}.{k}", f"{aid} não tem o campo ‘{k}’.", "Ação sem esse campo não tem dono nem alvo.")
        skill = ac.get("skill_alvo", "")
        if skill and skill not in PHASES:
            add("bloqueante", D["lider"], f"{aid}.skill_alvo", f"A skill alvo ‘{skill}’ não existe.", "Ação sem skill alvo válida não é executada por ninguém.", None, " | ".join(PHASES))
        if ac.get("tipo_mudanca") and ac["tipo_mudanca"] not in MUDANCAS:
            add("bloqueante", D["lider"], f"{aid}.tipo_mudanca", f"O tipo ‘{ac['tipo_mudanca']}’ não existe.", "Tipo de mudança define o que é verificado.", None, " | ".join(sorted(MUDANCAS)))
        st = ac.get("status", "")
        if st == "implementada":
            if not ac.get("teste_regressao") or not (root / ac["teste_regressao"]).exists():
                add("bloqueante", D["alvo"], aid, f"{aid} está implementada, mas o teste de regressão não existe.", "Mudança sem teste de regressão volta a quebrar sem aviso.", None, "caminho de um caso reproduzível da falha")
            cl = root / ".claude" / "skills" / skill / "CHANGELOG.md" if skill else None
            if not cl or not cl.exists() or aid not in cl.read_text(encoding="utf-8", errors="ignore"):
                add("bloqueante", D["alvo"], aid, f"{aid} não aparece no histórico da skill {skill} (CHANGELOG.md).", "Mudança sem histórico não é rastreável pela própria fase.", None, f"entrada com {aid} em .claude/skills/{skill}/CHANGELOG.md")
        elif st == "rejeitada":
            if not ac.get("motivo"):
                add("bloqueante", D["alvo"], aid, f"{aid} foi rejeitada sem motivo.", "Rejeição sem motivo esconde a falha de processo.")
        elif st in ("aberta", "em revisao"):
            try:
                idade = (today - datetime.strptime(ac.get("data_abertura", a.today), "%Y-%m-%d").date()).days
                if idade > 14:
                    add("importante", D["alvo"], aid, f"{aid} está {st} há {idade} dias. Qual é a decisão da skill alvo?", "Ação parada é falha que continua sem correção.", None, "implementada ou rejeitada com motivo")
            except ValueError:
                add("bloqueante", D["alvo"], aid, f"{aid} tem data de abertura inválida.", "Sem data não se mede a idade da ação.")
        elif st:
            add("bloqueante", D["lider"], aid, f"O status ‘{st}’ não existe.", "Status fora do conjunto impede acompanhar a ação.", None, "aberta | em revisao | implementada | rejeitada")

    # recorrência: mesma origem e tipo, sem ação implementada
    grupos = defaultdict(list)
    for fid, f in fals.items():
        grupos[(f.get("origem"), f.get("tipo"))].append(fid)
    for (orig, tipo), ids in grupos.items():
        if len(ids) >= 2 and orig and tipo:
            impl = any(acoes.get(x, {}).get("status") == "implementada" for fid in ids for x in [y.strip() for y in fals[fid].get("acao", "").split(",")])
            if not impl:
                add("importante", D["alvo"], f"{orig}/{tipo}", f"{len(ids)} falhas de {tipo} com origem em {orig} ({', '.join(ids)}) e nenhuma ação implementada. Qual regra da fase cobre isso?", "Recorrência indica que a correção pontual não resolveu a causa.", None, "ação implementada na skill de origem")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "RETROALIMENTAÇÃO INCOMPLETA (há bloqueantes)" if cnt["bloqueante"] else ("RETROALIMENTAÇÃO COM PENDÊNCIAS" if cnt["importante"] else "RETROALIMENTAÇÃO EM DIA")
    if a.json:
        print(json.dumps({"falhas": len(fals), "acoes": len(acoes), "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Retroalimentação em {root}", f"{len(fals)} falhas · {len(acoes)} ações · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
        rodada = gaps if a.all else ([g for g in gaps if g["prioridade"] == "bloqueante"][:a.max_blocking] or [g for g in gaps if g["prioridade"] == "importante"][:a.max_blocking])
        by = defaultdict(list)
        for g in rodada: by[g["destinatario"]].append(g)
        for dest, items in by.items():
            out.append(f"\n### Para: {dest}")
            for g in items:
                out.append(f"**{g['id']} [{g['prioridade']}] {g['item']}** {g['pergunta']}")
                out.append(f"- Por que importa: {g['por_que']}")
                if g["formato"]: out.append(f"- Formato: {g['formato']}")
        print("\n".join(out))
    sys.exit(1 if cnt["bloqueante"] else 0)

if __name__ == "__main__":
    main()
