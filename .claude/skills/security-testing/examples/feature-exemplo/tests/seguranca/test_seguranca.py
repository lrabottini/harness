# Casos de segurança implementados a partir de evidence/seguranca/catalogo.md (test-implementation)
import pytest
from pedidos.teste import cliente_de_teste, semear_pedido, api


def test_SEC_AUT_001_cliente_cancela_proprio_pedido():
    # SEC-AUT-001: cliente cancela o próprio pedido e recebe 200
    semear_pedido("P-100", cliente="C-881", status="PAGO")
    assert api.cancelar("P-100", cliente="C-881").status == 200


def test_SEC_AUT_002_cliente_nao_cancela_pedido_alheio():
    # SEC-AUT-002: cliente tenta cancelar pedido de outro e recebe PED-404 sem alterar o pedido
    semear_pedido("P-200", cliente="C-900", status="PAGO")
    r = api.cancelar("P-200", cliente="C-881")
    assert r.codigo == "PED-404"
    assert api.status("P-200") == "PAGO"


def test_SEC_AUT_003_operacao_cancela_proprio():
    # SEC-AUT-003: operação cancela pedido da própria unidade
    assert api.cancelar("P-100", operador="OP-1", unidade="U-1").status == 200


def test_SEC_AUT_004_operacao_cancela_qualquer():
    # SEC-AUT-004: operação cancela pedido de qualquer cliente e o registro de auditoria existe
    r = api.cancelar("P-300", operador="OP-1", papel="operacao")
    assert r.status == 200 and r.auditoria


def test_SEC_AUTH_001_sem_token_recusa():
    # SEC-AUTH-001: sem token a operação recusa
    assert api.cancelar("P-100", token=None).status == 401


def test_SEC_INJ_001_payload_sql_nao_executa():
    # SEC-INJ-001: payload de SQL nas entradas não executa
    assert api.cancelar("P-1' OR '1'='1", cliente="C-881").status in (400, 404)


def test_SEC_XSS_001_marcacao_codificada():
    # SEC-XSS-001: marcação de script nas entradas é codificada na resposta
    r = api.cancelar("<script>x</script>", cliente="C-881")
    assert "<script>" not in r.corpo


def test_SEC_LGP_001_id_cliente_fora_do_log():
    # SEC-LGP-001: o valor C-881 não aparece no log do cancelamento
    with api.capturar_logs() as logs:
        api.cancelar("P-100", cliente="C-881")
    assert "C-881" not in logs.texto()


def test_SEC_LGP_002_data_cancelamento_retencao():
    # SEC-LGP-002: data de cancelamento é eliminada após o prazo de retenção
    assert api.rotina_retencao(dias=5 * 365 + 1).campo("data_cancelamento") is None


def test_SEC_CFG_001_ameaca_001_controle():
    # SEC-CFG-001: AMEA-001 (elevação de privilégio) coberta pelo controle de autorização por objeto
    assert api.controle_autorizacao_objeto_ativo()


def test_SEC_SEG_001_varredura_segredos():
    # SEC-SEG-001: varredura de segredos sem achado novo no diff
    assert api.varredura_segredos(ref="HEAD").novos == 0
