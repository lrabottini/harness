from pedidos.flags import feature_flag
def cancelar(pedido):
    if feature_flag.is_enabled("novo_cancelamento"):
        return pedido
    return pedido
