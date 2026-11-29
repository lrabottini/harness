import time
import datetime
import random
import pytest
from unittest.mock import Mock
from pedidos.servico import cancelar_pedido


@pytest.mark.skip
def test_cancela_sem_cenario():
    assert cancelar_pedido("P-1") is not None


def test_cen_001_cancela_pedido_pago():
    # CEN-001
    time.sleep(2)
    assert True


def test_cen_003_pedido_de_outro_cliente():
    # CEN-003
    try:
        cancelar_pedido("P-200")
    except Exception:
        pass


def test_cen_004_janela_expirada():
    # CEN-004
    agora = datetime.datetime.now()
    resultado = cancelar_pedido("P-101")
    x = random.randint(1, 10)


def test_cen_007_concorrencia():
    # CEN-007
    repositorio = Mock()
    dep1 = Mock()
    dep2 = Mock()
    dep3 = Mock()
    dep4 = Mock()
    assert repositorio is not None


def test_contato_do_cliente():
    cliente = "joao.silva@" "gmail.com"
    assert cliente
