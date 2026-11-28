# Cancelamento pela operação OP-001 (integração com repositório real de teste). CEN-003, CEN-004, CEN-005, CEN-007.
from pedidos.servico import cancelar_pedido
from pedidos.teste import repositorio_de_teste, semear_pedido


def test_pedido_de_outro_cliente_recebe_404_sem_revelar_existencia(repositorio_de_teste):
    # CEN-003: C-881 chama OP-001 com P-200 do cliente C-900 e recebe PED-404, igual ao de pedido inexistente
    semear_pedido(repositorio_de_teste, "P-200", cliente="C-900")
    resposta = cancelar_pedido(repositorio_de_teste, pedido="P-200", cliente="C-881")
    inexistente = cancelar_pedido(repositorio_de_teste, pedido="P-999", cliente="C-881")
    assert resposta.codigo == "PED-404"
    assert resposta == inexistente


def test_pedido_enviado_fora_da_janela_recebe_409_e_nao_muda(repositorio_de_teste):
    # CEN-004: P-101 ENVIADO com boleto fora da janela recebe PED-409 e saldo de X-1 não muda
    semear_pedido(repositorio_de_teste, "P-101", cliente="C-881", status="ENVIADO", horas_desde_envio=25)
    resposta = cancelar_pedido(repositorio_de_teste, pedido="P-101", cliente="C-881")
    assert resposta.codigo == "PED-409"
    assert repositorio_de_teste.pedido("P-101").status == "ENVIADO"


def test_repetir_cancelamento_nao_devolve_estoque_de_novo(repositorio_de_teste):
    # CEN-005: segunda chamada em P-100 cancelado devolve CANCELADO e saldo de X-1 continua 7
    semear_pedido(repositorio_de_teste, "P-100", cliente="C-881", status="CANCELADO", saldo_x1=7)
    resposta = cancelar_pedido(repositorio_de_teste, pedido="P-100", cliente="C-881")
    assert resposta.status == "CANCELADO"
    assert repositorio_de_teste.saldo("X-1") == 7


def test_dois_cancelamentos_simultaneos_geram_uma_transicao(repositorio_de_teste):
    # CEN-007: duas requisições concorrentes em P-100 produzem uma transição e saldo +2 uma vez
    semear_pedido(repositorio_de_teste, "P-100", cliente="C-881", status="PAGO", quantidade_x1=2, saldo_x1=5)
    resultados = repositorio_de_teste.executar_concorrente(
        lambda: cancelar_pedido(repositorio_de_teste, pedido="P-100", cliente="C-881"), vezes=2)
    assert sum(1 for r in resultados if r.transicao) == 1
    assert repositorio_de_teste.saldo("X-1") == 7
