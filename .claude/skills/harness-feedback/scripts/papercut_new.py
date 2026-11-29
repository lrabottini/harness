#!/usr/bin/env python3
"""Cria um papercut (atrito) em docs/retro/papercuts/PC-NNN.md com identificador reservado de forma atômica.

Uso: papercut_new.py --skill <skill|harness|hook|plugin> --componente <skill|verificador|hook|referencia|template|processo>
        --severidade <baixa|media|alta> --titulo "..." --tentei "..." --esperava "..." --aconteceu "..." --sugestao "..."
        --evidencia "arquivo:linha ou verificador e código de saída" [--root .] [--data AAAA-MM-DD]
Recusa o registro se o texto tiver segredo ou dado pessoal (sem repetir o valor). Duas execuções simultâneas nunca
escrevem o mesmo arquivo: o arquivo é criado com O_EXCL e o número é recalculado se houver colisão."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, os, re, sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMPONENTES = ("skill", "verificador", "hook", "referencia", "template", "processo")
SEVERIDADES = ("baixa", "media", "alta")

def proximo(pasta):
    nums = [int(m.group(1)) for p in pasta.glob("PC-*.md") if (m := re.match(r"PC-(\d+)\.md$", p.name))]
    return (max(nums) if nums else 0) + 1

def achados_sensiveis(texto):
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        return [c for lvl, c, ln, _ in scan_text(texto) if lvl == "high"]
    except Exception:
        return []

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("skill", "componente", "severidade", "titulo", "tentei", "esperava", "aconteceu", "sugestao", "evidencia"):
        ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--data", default=date.today().isoformat())
    a = ap.parse_args()
    if a.componente not in COMPONENTES or a.severidade not in SEVERIDADES:
        print(f"componente deve ser um de {COMPONENTES} e severidade um de {SEVERIDADES}"); sys.exit(2)
    texto = " ".join([a.titulo, a.tentei, a.esperava, a.aconteceu, a.sugestao, a.evidencia])
    if (s := achados_sensiveis(texto)):
        print(f"RECUSADO: o texto contém {', '.join(sorted(set(s)))}. Remova o valor e descreva sem ele (ex.: 'chave de API em Config.cs:7').")
        sys.exit(3)
    pasta = Path(a.root) / "docs" / "retro" / "papercuts"
    pasta.mkdir(parents=True, exist_ok=True)
    for _ in range(20):
        n = proximo(pasta)
        destino = pasta / f"PC-{n:03d}.md"
        try:
            fd = os.open(destino, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(f"# PC-{n:03d} · {a.titulo}\n- data: {a.data}\n- skill: {a.skill}\n- componente: {a.componente}\n- severidade: {a.severidade}\n"
                    f"- status: nova\n- o_que_tentei: {a.tentei}\n- o_que_esperava: {a.esperava}\n- o_que_aconteceu: {a.aconteceu}\n"
                    f"- correcao_sugerida: {a.sugestao}\n- evidencia: {a.evidencia}\n- dono: \n")
        print(f"criado {destino.as_posix()}")
        return
    print("não consegui reservar um identificador após 20 tentativas"); sys.exit(4)

if __name__ == "__main__":
    main()
