# Consumidor de MSG-001 (integração). CEN-011 (duplicidade) e CEN-012 (falha repetida).
from pedidos.consumidor import processar_mensagem
from pedidos.teste import repositorio_de_teste, mensagem_cancelamento, consumidor_com_falha


def test_mensagem_repetida_nao_duplica_efeito_no_estoque(repositorio_de_teste):
    # CEN-011: a mesma MSG-001 entregue duas vezes mantém o saldo de X-1 em 7
    msg = mensagem_cancelamento("P-100", itens=[("X-1", 2)])
    processar_mensagem(repositorio_de_teste, msg)
    processar_mensagem(repositorio_de_teste, msg)
    assert repositorio_de_teste.saldo("X-1") == 7


def test_falha_repetida_envia_mensagem_para_analise_e_alerta(repositorio_de_teste, alertas):
    # CEN-012: três falhas seguidas em P-100 levam a mensagem para a fila de análise e geram alerta com P-100
    consumidor = consumidor_com_falha(vezes=3)
    msg = mensagem_cancelamento("P-100", itens=[("X-1", 2)])
    for _ in range(3):
        processar_mensagem(repositorio_de_teste, msg, consumidor=consumidor)
    assert repositorio_de_teste.fila_de_analise() == ["P-100"]
    assert "P-100" in alertas.ultimo()
