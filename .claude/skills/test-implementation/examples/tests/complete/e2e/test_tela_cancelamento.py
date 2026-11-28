# Jornada de cancelamento pela tela. CEN-018 (e2e, jornada crítica). Seletores por papel e data-testid.
from playwright.sync_api import Page, expect
from pedidos.teste_e2e import semear_pedido_pago_para_cliente, notificacoes_do_pedido


def test_cliente_cancela_pedido_pela_tela_e_recebe_uma_notificacao(page: Page, cliente_de_teste):
    # CEN-018: a tela mostra CANCELADO e exatamente uma notificação é registrada para P-100
    semear_pedido_pago_para_cliente(cliente_de_teste, "P-100")
    page.goto("/pedidos/P-100")
    page.get_by_role("button", name="Cancelar pedido").click()
    page.get_by_test_id("confirmar-cancelamento").click()
    expect(page.get_by_test_id("status-pedido")).to_have_text("CANCELADO")
    assert len(notificacoes_do_pedido("P-100")) == 1
