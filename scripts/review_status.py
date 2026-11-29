#!/usr/bin/env python3
"""Registro de revisões de especialistas: quais referências e skills já foram revisadas por quem deve revisar, e quais ficaram
desatualizadas porque o arquivo mudou depois da revisão.

Quem deve revisar cada arquivo está em docs/reviews/escopos.json; as revisões feitas, em docs/reviews/registro.json.
O hash normaliza o fim de linha (CRLF e LF dão o mesmo hash): o mesmo arquivo não fica 'desatualizado' por causa do SO.

Uso: review_status.py --root . [--minimo PCT] [--json] [--detalhe]
     review_status.py --root . --escopo ARQUIVO
     review_status.py --root . --registrar ARQUIVO --papel PAPEL --revisor ID [--observacao TEXTO] [--data AAAA-MM-DD]
Saída 1 se --minimo não for atingido; 2 em erro de uso. Sem --minimo é informativo (saída 0)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, hashlib, json, sys
from collections import defaultdict
from datetime import date
from pathlib import Path

def hash_arquivo(p):
    return "sha256:" + hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()

def carregar(root):
    d = root / "docs" / "reviews"
    def lj(nome, padrao):
        f = d / nome
        if not f.exists(): return padrao
        try: return json.loads(f.read_text(encoding="utf-8"))
        except Exception: print(f"ERRO: {f} não é JSON válido."); sys.exit(2)
    return lj("escopos.json", {}), lj("registro.json", {"revisoes": []})

def arquivos_alvo(root, esc):
    alvo = {}
    for s in sorted((root / ".claude" / "skills").glob("*")):
        if not s.is_dir(): continue
        papeis = esc.get("skills", {}).get(s.name)
        if not papeis: continue
        for f in [s / "SKILL.md"] + sorted((s / "references").glob("*.md")):
            if f.exists(): alvo[f.relative_to(root).as_posix()] = list(papeis)
    for f, papeis in esc.get("arquivos", {}).items():
        if (root / f).exists(): alvo[f] = list(papeis)
    return alvo

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="."); ap.add_argument("--minimo", type=float); ap.add_argument("--json", action="store_true"); ap.add_argument("--detalhe", action="store_true")
    ap.add_argument("--escopo"); ap.add_argument("--registrar"); ap.add_argument("--papel"); ap.add_argument("--revisor"); ap.add_argument("--observacao", default=""); ap.add_argument("--data", default=date.today().isoformat())
    a = ap.parse_args()
    root = Path(a.root); esc, reg = carregar(root); alvo = arquivos_alvo(root, esc); papeis_validos = set(esc.get("papeis", {}))
    if a.escopo:
        papeis = alvo.get(Path(a.escopo).as_posix())
        print(", ".join(papeis) if papeis else "arquivo fora do escopo de revisão"); sys.exit(0 if papeis else 2)
    if a.registrar:
        rel = Path(a.registrar).as_posix(); f = root / rel
        if not f.exists(): print(f"ERRO: {rel} não existe."); sys.exit(2)
        if not a.papel or not a.revisor: print("ERRO: --registrar exige --papel e --revisor."); sys.exit(2)
        if a.papel not in papeis_validos: print(f"ERRO: papel ‘{a.papel}’ inválido. Papéis: {', '.join(sorted(papeis_validos))}"); sys.exit(2)
        if rel not in alvo or a.papel not in alvo[rel]: print(f"ERRO: {rel} não exige revisão do papel ‘{a.papel}’ (exige: {', '.join(alvo.get(rel, [])) or 'nenhum'})."); sys.exit(2)
        reg.setdefault("revisoes", []).append({"arquivo": rel, "papel": a.papel, "revisor": a.revisor, "data": a.data, "hash": hash_arquivo(f), "observacao": a.observacao})
        (root / "docs" / "reviews" / "registro.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"revisão registrada: {rel} · {a.papel} · {a.data}"); return

    ultima = {}
    for r in reg.get("revisoes", []): ultima[(r["arquivo"], r["papel"])] = r
    por_papel = defaultdict(lambda: {"total": 0, "revisado": 0, "desatualizado": 0, "sem": 0}); linhas = []
    for rel, papeis in alvo.items():
        h = hash_arquivo(root / rel)
        for p in papeis:
            r = ultima.get((rel, p)); c = por_papel[p]; c["total"] += 1
            if not r: c["sem"] += 1; estado = "sem revisão"
            elif r["hash"] == h: c["revisado"] += 1; estado = f"revisado em {r['data']}"
            else: c["desatualizado"] += 1; estado = f"DESATUALIZADO (revisado em {r['data']}, o arquivo mudou)"
            linhas.append((rel, p, estado))
    tot = sum(c["total"] for c in por_papel.values()); rev = sum(c["revisado"] for c in por_papel.values())
    pct = 100.0 * rev / tot if tot else 100.0
    if a.json: print(json.dumps({"cobertura_pct": round(pct, 1), "total": tot, "revisado": rev, "por_papel": por_papel, "itens": linhas}, ensure_ascii=False, indent=1))
    else:
        print(f"# Revisões de especialistas: {rev} de {tot} pares arquivo×papel revisados e atuais ({pct:.0f}%)\n")
        print("| papel | exigidos | revisados | desatualizados | sem revisão |"); print("|---|---|---|---|---|")
        for p in sorted(por_papel): c = por_papel[p]; print(f"| {p} | {c['total']} | {c['revisado']} | {c['desatualizado']} | {c['sem']} |")
        pend = [x for x in linhas if not x[2].startswith("revisado")]
        if a.detalhe: print(); [print(f"- {r} · {p}: {e}") for r, p, e in pend]
        elif pend: print(f"\n{len(pend)} pendências (use --detalhe).")
    if a.minimo is not None and pct < a.minimo: print(f"\nCobertura {pct:.0f}% abaixo do mínimo de {a.minimo:.0f}%."); sys.exit(1)

if __name__ == "__main__":
    main()
