
import streamlit as st
import plotly.express as px

from data_processing import carregar_dados
from metrics import (
    receita_total,
    quantidade_pedidos,
    ticket_medio,
    clientes_unicos
)

st.set_page_config(
    page_title="Data Pilot",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Data Pilot")
st.subheader("Painel inteligente de vendas")

# Carregar dados
try:
    df = carregar_dados()

    # Menu lateral
    st.sidebar.title("Filtros")

    categorias = ["Todas"] + sorted(
        df["category"].dropna().unique().tolist()
    )

    categoria = st.sidebar.selectbox(
        "Selecione uma categoria",
        categorias
    )

    if categoria != "Todas":
        df = df[df["category"] == categoria]

    # Considerar somente pedidos concluídos
    vendas = df[df["status"] == "concluido"]

    # Indicadores
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Receita total",
        f"R$ {receita_total(df):,.2f}"
    )

    col2.metric(
        "Pedidos",
        quantidade_pedidos(df)
    )

    col3.metric(
        "Ticket médio",
        f"R$ {ticket_medio(df):,.2f}"
    )

    col4.metric(
        "Clientes únicos",
        clientes_unicos(df)
    )

    st.divider()

    # Gráfico mensal
    st.subheader("Receita por mês")

    if not vendas.empty:
        vendas = vendas.copy()

        vendas["mes"] = (
            vendas["date"].dt.to_period("M").astype(str)
        )

        mensal = (
            vendas.groupby("mes")["revenue"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            mensal,
            x="mes",
            y="revenue",
            title="Receita mensal",
            labels={
                "mes": "Mês",
                "revenue": "Receita (R$)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Não existem vendas concluídas.")

    st.success("Dados carregados com sucesso!")

except Exception as erro:
    st.error(f"Erro ao carregar o painel: {erro}")
    st.info("Verifique se os arquivos e a planilha estão configurados corretamente.")
