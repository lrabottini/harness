#!/usr/bin/env python3
"""Cria um incidente em docs/incidentes/INC-NNN.md com número reservado de forma atômica. Pensado para uso durante o incidente.

Uso: incident_new.py --titulo "..." --severidade SEV1..SEV4 --classe <classe> --servico <nome> --comandante "<papel>"
        --impacto "..." --dados-pessoais sim|nao --inicio AAAA-MM-DDTHH:MM [--deteccao AAAA-MM-DDTHH:MM]
        --detectada-por monitoramento|cliente|equipe|teste|terceiro [--root .]
Na dúvida entre duas severidades, escolha a maior: rebaixar depois é barato, subestimar não é.
Recusa o registro se o texto tiver segredo ou dado pessoal (sem repetir o valor)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, os, re, sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = json.loads((HERE.parent / "schema" / "incident-rules.json").read_text(encoding="utf-8"))

def sensiveis(texto):
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        return sorted({c for lvl, c, ln, _ in scan_text(texto) if lvl == "high"})
    except Exception:
        return []

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("titulo", "severidade", "classe", "servico", "comandante", "impacto", "inicio", "detectada-por"):
        ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--dados-pessoais", required=True, choices=["sim", "nao"])
    ap.add_argument("--deteccao"); ap.add_argument("--root", default=".")
    a = ap.parse_args()
    if a.severidade not in RULES["severidades"] or a.classe not in RULES["classes"] or a.detectada_por not in RULES["detectada_por"]:
        print("severidade, classe ou detectada-por inválidos"); sys.exit(2)
    deteccao = a.deteccao or datetime.now().strftime("%Y-%m-%dT%H:%M")
    for d in (a.inicio, deteccao):
        try: datetime.strptime(d, "%Y-%m-%dT%H:%M")
        except ValueError: print(f"data inválida: {d} (use AAAA-MM-DDTHH:MM)"); sys.exit(2)
    if (s := sensiveis(" ".join([a.titulo, a.impacto, a.comandante, a.servico]))):
        print(f"RECUSADO: o texto contém {', '.join(s)}. Descreva sem o valor (ex.: 'CPFs expostos em log').")
        sys.exit(3)
    pasta = Path(a.root) / "docs" / "incidentes"; pasta.mkdir(parents=True, exist_ok=True)
    for _ in range(20):
        nums = [int(m.group(1)) for p in pasta.glob("INC-*.md") if (m := re.match(r"INC-(\d+)\.md$", p.name))]
        n = (max(nums) if nums else 0) + 1
        destino = pasta / f"INC-{n:03d}.md"
        try: fd = os.open(destino, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError: continue
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(f"""# INC-{n:03d} · {a.titulo}
- severidade: {a.severidade}
- classe: {a.classe}
- status: aberto
- servico: {a.servico}
- comandante: {a.comandante}
- impacto: {a.impacto}
- dados_pessoais: {a.dados_pessoais}
- inicio: {a.inicio}
- deteccao: {deteccao}
- detectada_por: {a.detectada_por}
- mitigacao:
- acao_mitigacao:
- resolucao:
- causa_resumo:
- origem:
- fal:
- vuln:
- dpo_informado_em:
- anpd:
- titulares:
- mudanca_emergencial:
- correcao:
- revisao_posterior_em:

## Linha do tempo
| Hora | Evento | Função |
|---|---|---|
| {deteccao[11:]} | Incidente declarado | {a.comandante} |

## Comunicações
| Hora | Público | Canal | Resumo |
|---|---|---|---|

## Postmortem
<!-- Obrigatório para SEV1 e SEV2. Sem culpa: descreve o sistema, não pessoas. -->
""")
        print(f"criado {destino.as_posix()}"); return
    print("não consegui reservar um identificador após 20 tentativas"); sys.exit(4)

if __name__ == "__main__":
    main()
