
import streamlit as st
import plotly.express as px

from data_processing import carregar_dados
from metrics import (
    receita_total,
    quantidade_pedidos,
    ticket_medio,
    clientes_unicos,
    taxa_cancelamento
)
from ai_assistant import responder_pergunta

st.set_page_config(
    page_title="Data Pilot",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Data Pilot")
st.caption("Painel inteligente de análise de vendas")

try:
    df = carregar_dados()

    # Filtro de categorias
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

    # Indicadores
    col1, col2, col3, col4, col5 = st.columns(5)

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

    col5.metric(
        "Cancelamentos",
        f"{taxa_cancelamento(df):.1f}%"
    )

    st.divider()

    # Gráfico mensal
    st.subheader("📈 Receita por mês")

    vendas = df[df["status"] == "concluido"].copy()

    if not vendas.empty:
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

        st.plotly_chart(
            fig,
            use_container_width=True
        )
    else:
        st.info("Não existem vendas concluídas.")

    # Chat com IA
    st.divider()
    st.subheader("🤖 Converse com seus dados")

    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []

    for mensagem in st.session_state.mensagens:
        with st.chat_message(mensagem["role"]):
            st.markdown(mensagem["content"])

    pergunta = st.chat_input(
        "Pergunte algo sobre suas vendas..."
    )

    if pergunta:
        st.session_state.mensagens.append({
            "role": "user",
            "content": pergunta
        })

        with st.chat_message("user"):
            st.markdown(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Analisando seus dados..."):
                resposta = responder_pergunta(
                    pergunta,
                    df
                )
                st.markdown(resposta)

        st.session_state.mensagens.append({
            "role": "assistant",
            "content": resposta
        })

except Exception as erro:
    st.error(f"Erro no Data Pilot: {erro}")
    st.exception(erro)
