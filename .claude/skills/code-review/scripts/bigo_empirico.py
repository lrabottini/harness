#!/usr/bin/env python3
"""Validação empírica de Big O: ajusta medições (n, tempo) às classes de complexidade e compara com a declarada.

Uso: bigo_empirico.py medicoes.csv --declarado "O(n log n)" [--max-ruido 0.15] [--min-razao 8]
CSV com cabeçalho 'n,tempo_ms'. Use a mediana de pelo menos 5 execuções por tamanho, com aquecimento,
ambiente de paridade e tamanhos que cresçam pelo menos 8 vezes entre o menor e o maior.
Método: para cada modelo f(n), ajusta log(t) = log(c) + log(f(n)) e mede o resíduo; o melhor modelo é o de
menor resíduo (empate prefere a classe menor). Compara o melhor modelo com a declarada.
Código de saída: 0 consistente; 1 inconsistente (medição cresce mais que o declarado); 2 dados insuficientes
ou ruidosos (refazer a medição)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, csv, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from complexidade import parse_label, rank_str

MODELOS = [
    ((0, 0), "O(1)", lambda n: 1.0),
    ((0, 1), "O(log n)", lambda n: math.log2(n)),
    ((1, 0), "O(n)", lambda n: n),
    ((1, 1), "O(n log n)", lambda n: n * math.log2(n)),
    ((2, 0), "O(n²)", lambda n: n * n),
    ((2, 1), "O(n² log n)", lambda n: n * n * math.log2(n)),
    ((3, 0), "O(n³)", lambda n: n ** 3),
]

def ler(caminho):
    pts = []
    with open(caminho, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n, t = float(row["n"]), float(row["tempo_ms"])
            if n > 1 and t > 0: pts.append((n, t))
    return sorted(pts)

def ajustar(pts):
    """Retorna lista de (rank, nome, resíduo) ordenada pelo melhor ajuste."""
    resultados = []
    for rank, nome, f in MODELOS:
        r = [math.log(t) - math.log(f(n)) for n, t in pts]
        media = sum(r) / len(r)
        residuo = math.sqrt(sum((x - media) ** 2 for x in r) / len(r))
        resultados.append((rank, nome, residuo))
    melhor = min(x[2] for x in resultados)
    return sorted(resultados, key=lambda x: (round(x[2] - melhor, 2), x[0]))

def analisar(csv_path, declarado, max_ruido=0.15, min_razao=8.0):
    """API para o verificador de revisão. Retorna (status, melhor, resíduo, detalhe).
    status: 'consistente' | 'inconsistente' | 'insuficiente'."""
    pts = ler(csv_path)
    if len(pts) < 4:
        return "insuficiente", None, None, "menos de 4 tamanhos de entrada"
    razao = pts[-1][0] / pts[0][0]
    if razao < min_razao:
        return "insuficiente", None, None, f"faixa de n de {razao:.1f}x; mínimo {min_razao:.0f}x"
    ajuste = ajustar(pts)
    rank_m, nome_m, res_m = ajuste[0]
    decl = parse_label(declarado)
    if decl is None:
        return "insuficiente", nome_m, res_m, f"complexidade declarada não reconhecida: {declarado}"
    if res_m > max_ruido:
        return "insuficiente", nome_m, res_m, f"ruído alto (resíduo {res_m:.2f} > {max_ruido}): refazer a medição com mais execuções"
    if rank_m > decl:
        return "inconsistente", nome_m, res_m, f"o tempo cresce como {nome_m}, acima de {declarado}"
    return "consistente", nome_m, res_m, f"o tempo cresce como {nome_m}, dentro de {declarado}"

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--declarado", required=True)
    ap.add_argument("--max-ruido", type=float, default=0.15)
    ap.add_argument("--min-razao", type=float, default=8.0)
    a = ap.parse_args()
    status, melhor, res, detalhe = analisar(a.csv, a.declarado, a.max_ruido, a.min_razao)
    pts = ler(a.csv)
    print(f"medições: {len(pts)} tamanhos de n de {pts[0][0]:.0f} a {pts[-1][0]:.0f}" if pts else "sem medições")
    if pts:
        print("ajustes (menor resíduo primeiro):")
        for rank, nome, r in ajustar(pts):
            print(f"  {nome:<14} resíduo {r:.3f}")
    print(f"declarado: {a.declarado} · resultado: {status} · {detalhe}")
    sys.exit({"consistente": 0, "inconsistente": 1}.get(status, 2))

if __name__ == "__main__":
    main()
