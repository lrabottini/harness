from pedidos.flags import feature_flag

PRAZO_BOLETO_HORAS = 24

def pode_cancelar(pedido, horas_desde_envio):
    if pedido.status == "PAGO":
        return True
    if pedido.status == "ENVIADO" and pedido.pagamento == "boleto":
        return horas_desde_envio <= PRAZO_BOLETO_HORAS
    return False

def cancelar(pedido):
    if feature_flag.is_enabled("novo_cancelamento"):
        return pedido
    return pedido
