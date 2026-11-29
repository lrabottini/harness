#!/usr/bin/env python3
"""Modelo de capacidade de primeira ordem (antes do benchmark).

Lei de Little (concorrência), utilização alvo (nós), Lei de Amdahl (ganho paralelo).
Uso: capacity_model.py --rate 200 --latency-ms 150 --cores 8 --target-util 0.7 [--serial 0.1] [--workers-per-core 1]
Premissas são impressas. Não substitui a prova de performance (PERF-xxx)."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, math

def model(rate, latency_ms, cores, target_util, serial=None, workers_per_core=1.0):
    if rate <= 0 or latency_ms <= 0 or cores <= 0 or not (0 < target_util <= 1):
        raise ValueError("entradas devem ser positivas e target_util em (0, 1]")
    w = latency_ms / 1000.0
    concurrency = rate * w                                  # Little: L = λ × W
    per_node_slots = cores * workers_per_core * target_util # folga para atingir a utilização alvo
    nodes = max(1, math.ceil(concurrency / per_node_slots))
    util_at_nodes = concurrency / (nodes * cores * workers_per_core)
    out = {
        "taxa_pico_req_s": rate,
        "tempo_servico_ms": latency_ms,
        "concorrencia_media_L": round(concurrency, 2),
        "slots_por_no_com_folga": round(per_node_slots, 2),
        "nos_necessarios": nodes,
        "utilizacao_com_esses_nos": round(util_at_nodes, 3),
    }
    if serial is not None:
        if not (0 <= serial <= 1):
            raise ValueError("serial em [0, 1]")
        s = serial
        out["ganho_maximo_amdahl"] = round(1 / (s + (1 - s) / cores), 2) if s < 1 else 1.0
        out["ganho_limite_amdahl_infinitos_nucleos"] = round(1 / s, 2) if s > 0 else float("inf")
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rate", type=float, required=True, help="taxa de pico em requisições por segundo (do QAS)")
    ap.add_argument("--latency-ms", type=float, required=True, help="tempo médio de serviço por requisição (medido ou estimado)")
    ap.add_argument("--cores", type=int, required=True, help="núcleos por nó")
    ap.add_argument("--target-util", type=float, default=0.7, help="utilização alvo (padrão 0.7)")
    ap.add_argument("--serial", type=float, help="fração serial medida, para Amdahl")
    ap.add_argument("--workers-per-core", type=float, default=1.0)
    a = ap.parse_args()
    r = model(a.rate, a.latency_ms, a.cores, a.target_util, a.serial, a.workers_per_core)
    print("Premissas: concorrência por Little; nós dimensionados para a utilização alvo; latência de serviço constante (não inclui contenção de lock nem I/O compartilhado).")
    for k, v in r.items(): print(f"{k}: {v}")

if __name__ == "__main__":
    main()
