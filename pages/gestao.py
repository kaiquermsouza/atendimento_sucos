import streamlit as st
import pandas as pd
from supabase_client import supabase

st.set_page_config(page_title="Gestão", layout="centered")

st.title("🔐 Área de Gestão")

# =========================
# 🔹 CONTROLE DE SESSÃO
# =========================

if "logado" not in st.session_state:
    st.session_state.logado = False

# =========================
# 🔹 LOGIN (OBRIGATÓRIO)
# =========================

if not st.session_state.logado:

    st.subheader("Login")

    usuario = st.text_input("Usuário")
    senha = st.text_input("Senha", type="password")

    if st.button("Entrar"):

        res = supabase.table("usuarios").select("*").execute()
        usuarios = res.data

        for u in usuarios:
            if u["email"] == usuario and u["senha"] == senha:
                st.session_state.logado = True
                st.success("Login realizado!")
                st.rerun()

        st.error("Usuário ou senha inválidos")

# =========================
# 🔹 DASHBOARD (SÓ LOGADO)
# =========================

else:

    st.success("✅ Acesso liberado")

    # 🔴 BOTÃO SAIR (agora aparece)
    if st.button("🚪 Sair"):
        st.session_state.logado = False
        st.rerun()

    st.header("📊 Dashboard")

    # =========================
    # 🔹 BUSCAR DADOS
    # =========================

    visitas_res = supabase.table("visitas").select("*").execute()
    produtos_res = supabase.table("produtos").select("*").execute()

    df_visitas = pd.DataFrame(visitas_res.data)
    df_produtos = pd.DataFrame(produtos_res.data)

    # =========================
    # 🔹 KPIs
    # =========================

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total de Visitas", len(df_visitas))

    with col2:
        st.metric("Total de Produtos", len(df_produtos))

    with col3:
        total_critico = df_produtos["venc_7"].sum()
        st.metric("⚠️ Produtos Críticos (≤7 dias)", int(total_critico))

    # =========================
    # 🔹 GRÁFICO ORDENADO
    # =========================

    st.subheader("⚠️ Distribuição de Validade")

    total_v7 = df_produtos["venc_7"].sum()
    total_v15 = df_produtos["venc_15"].sum()
    total_v30 = df_produtos["venc_30"].sum()
    total_vmais = df_produtos["venc_mais"].sum()

    # 🔥 ORDEM CORRETA DEFINIDA
    df_chart = pd.DataFrame({
        "Faixa": ["≤7 dias", "≤15 dias", "≤30 dias", ">30 dias"],
        "Quantidade": [total_v7, total_v15, total_v30, total_vmais]
    })

    st.bar_chart(df_chart.set_index("Faixa"))

    # =========================
    # 🔹 JOIN
    # =========================

    df = df_produtos.merge(df_visitas, left_on="visita_id", right_on="id")

    # =========================
    # 🔹 RANKING LOJAS
    # =========================

    st.subheader("🏪 Lojas com mais risco")

    ranking_lojas = (
        df.groupby("loja")["venc_7"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(ranking_lojas)

    # =========================
    # 🔹 RANKING PROMOTORES
    # =========================

    st.subheader("👤 Promotores mais ativos")

    ranking_promotores = (
        df_visitas["visitador"]
        .value_counts()
    )

    st.bar_chart(ranking_promotores)