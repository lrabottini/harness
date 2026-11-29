#!/usr/bin/env python3
"""Confere os papercuts: formato, estado, promoção para FAL, idade e recorrência. Não decide a correção.

Uso: papercut_check.py --root . [--today AAAA-MM-DD] [--skills .claude/skills] [--listar] [--all] [--json]
Código de saída 1 se houver bloqueante (campo ausente, valor inválido, segredo ou PII, promoção sem FAL)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, re, sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
COMPONENTES = {"skill", "verificador", "hook", "referencia", "template", "processo"}
SEVERIDADES = {"baixa", "media", "alta"}
STATUS = {"nova", "triada", "promovida", "resolvida", "descartada", "duplicada"}
EXTRA_SKILL = {"harness", "hook", "plugin"}
OBRIG = ("data", "skill", "componente", "severidade", "status", "o_que_tentei", "o_que_esperava", "o_que_aconteceu", "correcao_sugerida", "evidencia")
NARRATIVA = ("o_que_tentei", "o_que_esperava", "o_que_aconteceu", "correcao_sugerida")
VAGO = re.compile(r"^\s*(n/?a|tbd|a definir|nenhuma?|-|\.+|tentar de novo|repetir)\s*\.?\s*$", re.I)

def kv(path):
    out = {}
    for l in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"^\s*-?\s*([a-z_]+)\s*:\s*(.*)$", l)
        if m and m.group(1) not in out: out[m.group(1)] = m.group(2).strip()
    return out

def sensiveis(texto):
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        return sorted({c for lvl, c, ln, _ in scan_text(texto) if lvl == "high"})
    except Exception:
        return []

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--skills", default=None)
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--all", action="store_true"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    root = Path(a.root); hoje = datetime.strptime(a.today, "%Y-%m-%d").date()
    skills_dir = Path(a.skills) if a.skills else root / ".claude" / "skills"
    skills = {p.name for p in skills_dir.iterdir() if p.is_dir()} if skills_dir.exists() else set()
    pasta = root / "docs" / "retro" / "papercuts"
    pcs = {p.stem: (p, kv(p)) for p in sorted(pasta.glob("PC-*.md"))} if pasta.exists() else {}
    if a.listar:
        for pid, (p, d) in pcs.items():
            t = re.match(r"#\s*PC-\d+\s*·\s*(.*)", p.read_text(encoding="utf-8", errors="ignore"))
            print(f"{pid} | {d.get('skill','?')} | {d.get('componente','?')} | {d.get('status','?')} | {t.group(1) if t else ''}")
        return
    gaps = []
    def add(p, d, item, q, why, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "formato": fmt})
    DONO = "Dono da skill"; TRIAGEM = "Triagem (dono do harness)"
    for pid, (p, d) in pcs.items():
        for k in OBRIG:
            if not d.get(k): add("bloqueante", DONO, f"{pid}.{k}", f"{pid} não tem o campo ‘{k}’.", "Papercut incompleto não deixa o dono reproduzir nem corrigir.")
        if d.get("skill") and d["skill"] not in skills | EXTRA_SKILL:
            add("bloqueante", TRIAGEM, f"{pid}.skill", f"A skill ‘{d['skill']}’ não existe (use o nome da skill, harness, hook ou plugin).", "Sem destinatário válido o papercut não chega ao dono.")
        if d.get("componente") and d["componente"] not in COMPONENTES: add("bloqueante", TRIAGEM, f"{pid}.componente", f"Componente ‘{d['componente']}’ inválido.", "Componente agrupa os papercuts.", " | ".join(sorted(COMPONENTES)))
        if d.get("severidade") and d["severidade"] not in SEVERIDADES: add("bloqueante", TRIAGEM, f"{pid}.severidade", f"Severidade ‘{d['severidade']}’ inválida.", "Severidade define a urgência da triagem.", " | ".join(sorted(SEVERIDADES)))
        if d.get("status") and d["status"] not in STATUS: add("bloqueante", TRIAGEM, f"{pid}.status", f"Status ‘{d['status']}’ inválido.", "Status define o que acontece com o papercut.", " | ".join(sorted(STATUS)))
        try: dt = datetime.strptime(d.get("data", ""), "%Y-%m-%d").date()
        except ValueError: dt = None; add("bloqueante", DONO, f"{pid}.data", f"{pid} tem data inválida.", "Sem data não se mede a idade do papercut.")
        for k in NARRATIVA:
            v = d.get(k, "")
            if v and (VAGO.match(v) or len(v) < 15):
                add("importante", DONO, f"{pid}.{k}", f"{pid}: ‘{k}’ está vago ({v[:30]!r}). Diga o que, onde e com que resultado.", "Papercut vago não é acionável.")
        s = d.get("status")
        if s == "promovida":
            fal = d.get("promovida_para", "")
            if not re.fullmatch(r"FAL-\d+", fal) or not (root / "docs" / "retro" / "falhas" / f"{fal}.md").exists():
                add("bloqueante", TRIAGEM, pid, f"{pid} está promovido para ‘{fal or 'nada'}’, que não existe em docs/retro/falhas/.", "Promover sem FAL perde o vínculo com a retroalimentação.", "promovida_para: FAL-NNN existente")
        if s == "resolvida" and not d.get("resolvida_em"): add("bloqueante", DONO, pid, f"{pid} está resolvida sem ‘resolvida_em’ (versão ou commit).", "Resolução sem referência não se verifica.", "resolvida_em: plugin 2.1.3 | commit abc1234")
        if s == "descartada" and not d.get("motivo"): add("bloqueante", TRIAGEM, pid, f"{pid} foi descartada sem motivo.", "Descarte sem motivo some com o sinal.", "motivo: ...")
        if s == "duplicada" and not (d.get("duplicata_de") and d["duplicata_de"] in pcs): add("bloqueante", TRIAGEM, pid, f"{pid} é duplicata de ‘{d.get('duplicata_de') or 'nada'}’, que não existe.", "Duplicata sem original some com o sinal.", "duplicata_de: PC-NNN existente")
        if s in ("triada", "promovida") and not d.get("dono"): add("importante", TRIAGEM, pid, f"{pid} foi triada sem dono.", "Triagem sem dono não gera correção.")
        if (ach := sensiveis(p.read_text(encoding="utf-8", errors="ignore"))):
            add("bloqueante", "Segurança", pid, f"{pid} contém {', '.join(ach)}. Remova o valor do arquivo (e do histórico, se já foi commitado).", "Papercut é versionado e visível a todo o time.")
        if dt:
            idade = (hoje - dt).days
            if s == "nova" and idade > 7: add("importante", TRIAGEM, pid, f"{pid} está nova há {idade} dias. Quem tria?", "Sinal sem triagem desmotiva quem registra e repete o atrito.")
            if s == "nova" and d.get("severidade") == "alta" and idade > 2: add("importante", TRIAGEM, pid, f"{pid} é de severidade alta e está nova há {idade} dias.", "Atrito alto trava o trabalho de quem usa a skill.")
            if s == "triada" and idade > 14: add("importante", d.get("dono") or DONO, pid, f"{pid} está triada há {idade} dias sem resolução ou promoção.", "Triada sem destino é fila parada.")
    grupos = defaultdict(list)
    for pid, (_, d) in pcs.items():
        if d.get("status") in ("nova", "triada") and d.get("skill") and d.get("componente"): grupos[(d["skill"], d["componente"])].append(pid)
    for (sk, comp), ids in grupos.items():
        if len(ids) >= 3: add("importante", TRIAGEM, f"{sk}/{comp}", f"{len(ids)} papercuts abertos em {sk}/{comp} ({', '.join(ids)}). Promova para FAL com ACAO na skill.", "Três sinais iguais deixam de ser atrito isolado: é falha de processo.", "FAL-NNN e ACAO-NNN")
    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    abertos = sum(1 for _, (_, d) in pcs.items() if d.get("status") in ("nova", "triada"))
    verdict = "PAPERCUTS INCONSISTENTES (há bloqueantes)" if cnt["bloqueante"] else ("PAPERCUTS COM PENDÊNCIAS" if cnt["importante"] else "PAPERCUTS EM DIA")
    if a.json:
        print(json.dumps({"papercuts": len(pcs), "abertos": abertos, "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Papercuts em {root}", f"{len(pcs)} papercuts · {abertos} abertos · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes → **{verdict}**", ""]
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
