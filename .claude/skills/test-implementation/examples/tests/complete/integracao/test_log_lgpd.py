# Mascaramento de dado pessoal nos logs do cancelamento. CEN-021 (LGPD).
from pedidos.servico import cancelar_pedido
from pedidos.teste import repositorio_de_teste, semear_pedido, capturar_logs


def test_log_nao_contem_id_cliente_em_claro(repositorio_de_teste):
    # CEN-021: o valor C-881 não aparece em nenhuma linha de log e o log exibe o pseudônimo C-***
    semear_pedido(repositorio_de_teste, "P-100", cliente="C-881", status="PAGO")
    with capturar_logs() as logs:
        cancelar_pedido(repositorio_de_teste, pedido="P-100", cliente="C-881")
    texto = "\n".join(logs.linhas())
    assert "C-881" not in texto
    assert "C-***" in texto
