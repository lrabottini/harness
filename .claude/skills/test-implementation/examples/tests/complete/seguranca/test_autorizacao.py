# Autorização por papel (abuso). CEN-014: cliente não cancela pedido de outro cliente.
from pedidos.servico import cancelar_pedido
from pedidos.teste import repositorio_de_teste, semear_pedido


def test_cliente_nao_cancela_pedido_de_outro_cliente(repositorio_de_teste):
    # CEN-014: C-881 tenta cancelar P-200 do cliente C-900; recebe PED-404 e P-200 não muda
    semear_pedido(repositorio_de_teste, "P-200", cliente="C-900", status="PAGO", saldo_x1=5)
    resposta = cancelar_pedido(repositorio_de_teste, pedido="P-200", cliente="C-881")
    assert resposta.codigo == "PED-404"
    assert repositorio_de_teste.pedido("P-200").status == "PAGO"
    assert repositorio_de_teste.saldo("X-1") == 5
