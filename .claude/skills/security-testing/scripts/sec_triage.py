#!/usr/bin/env python3
"""Triagem de segurança: achados brutos viram vulnerabilidades (VULN-NNN) com dono, prazo e pacote de envio,
e cada escape vira falha de retroalimentação (FAL) com ação (ACAO) na fase que deveria ter pego o problema.

Uso: sec_triage.py --feature-dir docs/specs/<f> --root <raiz-do-projeto> [--today AAAA-MM-DD]
Entradas: evidence/seguranca/achados-brutos.json e, opcional, evidence/seguranca/triagem.json com decisões:
  {"<fingerprint ou regra>": {"decisao": "falso-positivo", "prova": "caminho/da/prova.md", "motivo": "..."}}
Saídas (na raiz do projeto):
  docs/security/vulns/VULN-NNN.md   solicitação de correção, uma por achado
  docs/security/registro.md         índice: severidade, dono, prazo, status, cadeia
  docs/security/envio-correcao.md   pacote de envio agrupado por dono
  docs/security/registro.json       estado persistente (reexecução não duplica; ausência em nova execução resolve)
  docs/retro/falhas/FAL-NNN.md e docs/retro/acoes/ACAO-NNN.md, para cada escape
Regras: a severidade sobe pelo contexto (componente sensível); só a triagem humana (triagem.json) rebaixa ou
marca falso positivo, com prova. Um achado só é 'resolvida' se a ferramenta que o gerou foi executada de novo."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, hashlib, json, re, sys
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SCHEMA = HERE.parent / "schema" / "security-rules.json"
NIVEIS = ["baixa", "media", "alta", "critica"]
ESCALA = {"baixa": "media", "media": "alta", "alta": "critica", "critica": "critica"}
FAL_SEV = {"critica": "alta", "alta": "alta", "media": "media", "baixa": "baixa"}

def fingerprint(f):
    base = f"{f['fonte']}|{f['regra']}|{f.get('arquivo','')}|{f.get('linha') or ''}|{f.get('sec_id') or ''}"
    return hashlib.sha1(base.encode("utf-8")).hexdigest()[:12]

def next_id(dir_, prefix):
    nums = [int(m.group(1)) for p in dir_.glob(f"{prefix}-*.md") if (m := re.match(rf"{prefix}-(\d+)\.md", p.name))] if dir_.exists() else []
    return (max(nums) if nums else 0) + 1

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    a = ap.parse_args()
    S = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    fdir, root = Path(a.feature_dir), Path(a.root)
    hoje = datetime.strptime(a.today, "%Y-%m-%d").date()
    brutos_p = fdir / "evidence" / "seguranca" / "achados-brutos.json"
    if not brutos_p.exists():
        print("Falta achados-brutos.json. Rode sec_run.py antes."); sys.exit(2)
    brutos = json.loads(brutos_p.read_text(encoding="utf-8"))
    triagem_p = fdir / "evidence" / "seguranca" / "triagem.json"
    triagem = json.loads(triagem_p.read_text(encoding="utf-8")) if triagem_p.exists() else {}
    sec_dir = root / "docs" / "security"
    vulns_dir = sec_dir / "vulns"
    vulns_dir.mkdir(parents=True, exist_ok=True)
    reg_p = sec_dir / "registro.json"
    reg = json.loads(reg_p.read_text(encoding="utf-8")) if reg_p.exists() else {"vulns": {}, "fals": {}}
    fal_dir, acao_dir = root / "docs" / "retro" / "falhas", root / "docs" / "retro" / "acoes"
    fal_dir.mkdir(parents=True, exist_ok=True); acao_dir.mkdir(parents=True, exist_ok=True)
    sens = [s.lower() for s in S["escalonamento_contexto"]["componentes_sensiveis"]]
    fontes_run = set(brutos.get("fontes", {}).keys())
    vistos = set()
    novas, escapes, falsos = [], [], []

    for f in brutos.get("achados", []):
        fp = fingerprint(f)
        vistos.add(fp)
        if fp in reg["vulns"]:
            continue
        dec = triagem.get(fp) or triagem.get(f["regra"]) or {}
        tipo = S["tipos"].get(f["categoria"], S["tipos"]["configuracao"])
        base = f["sev_ferramenta"]
        final, motivo = base, ""
        if dec.get("decisao") == "falso-positivo":
            if not dec.get("prova") or not (fdir / dec["prova"]).exists() and not (root / dec["prova"]).exists():
                print(f"Falso positivo {fp} sem prova existente. Mantido como achado."); dec = {}
            else:
                final, motivo = "baixa", "falso positivo com prova: " + dec["prova"]
        if not motivo:
            blob = (f.get("arquivo", "") + " " + f.get("descricao", "")).lower()
            hit = next((s for s in sens if s in blob), None)
            if hit and final in ("baixa", "media"):
                final = ESCALA[final]; motivo = f"escalonado por componente sensível ({hit})"
        num = len(reg["vulns"]) + 1
        vid = f"VULN-{num:03d}"
        prazo = (hoje + timedelta(days=S["sla_dias"][final])).isoformat() if dec.get("decisao") != "falso-positivo" else ""
        status = "falso-positivo" if dec.get("decisao") == "falso-positivo" else "aberta"
        reg["vulns"][fp] = {"id": vid, "fonte": f["fonte"], "regra": f["regra"], "severidade_base": base, "severidade": final,
                            "motivo_escalonamento": motivo, "categoria": f["categoria"], "dono": tipo["dono"], "origem": tipo["origem"],
                            "prazo": prazo, "status": status, "arquivo": f.get("arquivo", ""), "linha": f.get("linha"),
                            "descricao": f.get("descricao", ""), "cwe": f.get("cwe", ""), "wstg": tipo["wstg"], "asvs": tipo["asvs"],
                            "attck": tipo["attck"], "criado": a.today, "fal": None}
        novas.append(fp)
        if status == "aberta":
            corpo = f"""# {vid} · {f['descricao'][:90]}
- status: aberta
- feature: {fdir.name}
- severidade: {final} (base da ferramenta: {base}){(' · ' + motivo) if motivo else ''}
- fonte: {f['fonte']} · regra: {f['regra']} · CWE: {f.get('cwe') or 'n/a'}
- local: {f.get('arquivo', '')}{(':' + str(f['linha'])) if f.get('linha') else ''}
- categoria: {f['categoria']} · WSTG: {tipo['wstg']} · ASVS: {tipo['asvs']} · ATT&CK: {tipo['attck']}
- dono da correção: {tipo['dono']}
- fase de origem: {tipo['origem']} · detectada: {S['fase_deteccao']}
- prazo: {prazo}
- evidência: {f.get('evidencia', '')}
- correção esperada: remover a causa (não apenas o sintoma) e confirmar com o caso de regressão abaixo
- regressão obrigatória: {f.get('sec_id') or 'novo caso SEC-xxx no catálogo, com teste em tests/seguranca/'}
"""
            (vulns_dir / f"{vid}.md").write_text(corpo, encoding="utf-8")
        # escape: origem anterior à fase de detecção
        ordem = S["fases_ordem"]
        if status == "aberta" and tipo["origem"] in ordem and ordem.index(tipo["origem"]) < ordem.index(S["fase_deteccao"]):
            escapes.append(fp)
            nf = next_id(fal_dir, "FAL"); na = next_id(acao_dir, "ACAO")
            fal_id, acao_id = f"FAL-{nf:03d}", f"ACAO-{na:03d}"
            reg["vulns"][fp]["fal"] = fal_id
            (fal_dir / f"{fal_id}.md").write_text(f"""# {fal_id} · vulnerabilidade de {f['categoria']} que escapou de {tipo['origem']}
- data: {a.today}
- feature: {fdir.name}
- origem: {tipo['origem']}
- detectada: {S['fase_deteccao']}
- tipo: seguranca
- severidade: {FAL_SEV[final]}
- status: aberta
- descricao: {vid}: {f['descricao']}
- evidencia: {vid} em {sec_dir / 'vulns' / (vid + '.md')}
- causa_raiz: a definir pela fase de origem
- gap_do_processo: a definir pela fase de origem: qual regra, checagem ou pergunta deveria ter barrado esta classe de problema
- correcao_imediata: {vid} enviada ao dono ({tipo['dono']})
- acao: {acao_id}
""", encoding="utf-8")
            (acao_dir / f"{acao_id}.md").write_text(f"""# {acao_id} · cobrir {f['categoria']} na fase {tipo['origem']}
- falhas: {fal_id}
- skill_alvo: {tipo['origem']}
- tipo_mudanca: regra
- descricao: a fase de origem revisa sua regra ou pergunta para que esta classe de vulnerabilidade seja barrada antes da implementação.
- arquivo_alvo: .claude/skills/{tipo['origem']}/ (definir o arquivo ao aceitar a ação)
- status: aberta
- data_abertura: {a.today}
""", encoding="utf-8")
            reg["fals"][fal_id] = fp

    # resolvidas: não apareceram nesta execução, mas a fonte foi executada de novo
    resolvidas = []
    for fp, v in reg["vulns"].items():
        if fp not in vistos and v["status"] == "aberta" and v["fonte"] in fontes_run:
            v["status"] = "resolvida-verificada"; v["fechada"] = a.today; resolvidas.append(v["id"])
            p = vulns_dir / f"{v['id']}.md"
            if p.exists(): p.write_text(p.read_text(encoding="utf-8") + f"\n- status: resolvida-verificada em {a.today} (fonte {v['fonte']} reexecutada)\n", encoding="utf-8")
            if v.get("fal"):
                fp_fal = fal_dir / f"{v['fal']}.md"
                if fp_fal.exists():
                    fp_fal.write_text(fp_fal.read_text(encoding="utf-8").replace("- status: aberta", "- status: tratada", 1), encoding="utf-8")

    # cadeias: dois ou mais achados alta/média no mesmo componente, com categorias de acesso ou dado
    comp = {}
    for fp, v in reg["vulns"].items():
        if v["status"] == "aberta" and v["severidade"] in ("alta", "media"):
            key = "/".join(v["arquivo"].split("/")[:2]) or "raiz"
            comp.setdefault(key, []).append(v)
    cadeias = {}
    for key, items in comp.items():
        cats = {i["categoria"] for i in items}
        if len(items) >= 2 and cats & {"autorizacao", "autenticacao", "injecao", "segredo", "xss", "lgpd"}:
            cadeias[f"CH-{len(cadeias)+1:02d}"] = {"componente": key, "vulns": [i["id"] for i in items]}

    reg_p.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    linhas = ["# Registro de vulnerabilidades", f"Atualizado em {a.today} · feature {fdir.name}", "",
              "| VULN | Severidade | Status | Dono | Prazo | Categoria | Local | FAL |", "|---|---|---|---|---|---|---|---|"]
    for v in sorted(reg["vulns"].values(), key=lambda x: x["id"]):
        linhas.append(f"| {v['id']} | {v['severidade']} | {v['status']} | {v['dono']} | {v['prazo'] or '-'} | {v['categoria']} | {v['arquivo']} | {v['fal'] or '-'} |")
    if cadeias:
        linhas += ["", "## Cadeias de ataque (avaliar combinação)"]
        for cid, c in cadeias.items():
            linhas.append(f"- {cid} em {c['componente']}: {', '.join(c['vulns'])}")
    (sec_dir / "registro.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    envio = ["# Envio para correção", f"Gerado em {a.today}. Este é o pacote de envio; a abertura de tickets exige conector de sistema de tickets configurado.", ""]
    por_dono = {}
    for v in reg["vulns"].values():
        if v["status"] == "aberta": por_dono.setdefault(v["dono"], []).append(v)
    for dono, items in sorted(por_dono.items()):
        envio.append(f"## {dono}")
        for v in sorted(items, key=lambda x: (NIVEIS.index(x["severidade"]) * -1, x["id"])):
            envio.append(f"- **{v['id']}** [{v['severidade']}] prazo {v['prazo']}: {v['descricao'][:100]} ({v['arquivo']})")
        envio.append("")
    if not por_dono: envio.append("Nenhuma vulnerabilidade aberta.")
    (sec_dir / "envio-correcao.md").write_text("\n".join(envio) + "\n", encoding="utf-8")

    print(f"novas: {len(novas)} · escapes com FAL: {len(escapes)} · resolvidas verificadas: {len(resolvidas)} · cadeias: {len(cadeias)} · abertas: {sum(1 for v in reg['vulns'].values() if v['status']=='aberta')}")

if __name__ == "__main__":
    main()
