# Carga de OP-001 (performance, ambiente de paridade). CEN-016: p95 ≤ 800 ms em 3 execuções, erro ≤ 1%.
from pedidos.teste_carga import executar_carga, resumir


def test_latencia_p95_de_op001_sob_200_req_s():
    # CEN-016: 200 req/s por 20 minutos, p95 ≤ 800 ms e erro ≤ 1% em todas as execuções
    execucoes = [resumir(executar_carga(taxa=200, duracao_min=20)) for _ in range(3)]
    assert all(e.p95_ms <= 800 for e in execucoes)
    assert all(e.erro_pct <= 1.0 for e in execucoes)
