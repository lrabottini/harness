# Regras de cancelamento (unitário). Derivados de CEN-001, CEN-002 e CEN-008. Exemplo estrutural: depende do código de produção.
import pytest
from pedidos.regras import pode_cancelar, mudar_status
from pedidos.modelo import Pedido, Item


def test_cancela_pedido_pago_e_devolve_estoque():
    # CEN-001: pedido PAGO com 2 unidades de X-1 e saldo 5 passa a CANCELADO e saldo 7
    pedido = Pedido("P-100", status="PAGO", itens=[Item("X-1", quantidade=2)])
    estoque = {"X-1": 5}
    resultado = mudar_status(pedido, "CANCELADO", estoque)
    assert resultado.status == "CANCELADO"
    assert estoque["X-1"] == 7


def test_recusa_cancelamento_de_boleto_enviado_fora_da_janela():
    # CEN-002: pedido ENVIADO com boleto há 25 horas é recusado com PED-409
    pedido = Pedido("P-101", status="ENVIADO", pagamento="boleto", horas_desde_envio=25)
    with pytest.raises(ValueError) as erro:
        pode_cancelar(pedido)
    assert "PED-409" in str(erro.value)


def test_transicao_enviado_para_cancelado_e_proibida():
    # CEN-008: ENVIADO → CANCELADO é recusada e o status permanece ENVIADO
    pedido = Pedido("P-101", status="ENVIADO")
    with pytest.raises(ValueError) as erro:
        mudar_status(pedido, "CANCELADO", {})
    assert "PED-409" in str(erro.value)
    assert pedido.status == "ENVIADO"
