
def filtrar_concluidos(df):
    return df[df["status"] == "concluido"]


def receita_total(df):
    dados = filtrar_concluidos(df)
    return dados["revenue"].sum()


def quantidade_pedidos(df):
    dados = filtrar_concluidos(df)
    return dados["order_id"].nunique()


def ticket_medio(df):
    dados = filtrar_concluidos(df)

    pedidos = dados["order_id"].nunique()

    if pedidos == 0:
        return 0

    return receita_total(dados) / pedidos


def clientes_unicos(df):
    dados = filtrar_concluidos(df)
    return dados["customer_id"].nunique()


def taxa_cancelamento(df):
    if len(df) == 0:
        return 0

    cancelados = df[df["status"] == "cancelado"]

    return len(cancelados) / len(df) * 100
