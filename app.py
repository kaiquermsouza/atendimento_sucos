import streamlit as st
from supabase_client import supabase
from datetime import datetime

st.set_page_config(page_title="Gestão de Sucos", layout="centered")

st.title("📊 Gestão de Sucos")

# =========================
# 🔹 BUSCAR DADOS BASE
# =========================

# Produtos
produtos_res = supabase.table("produtos_base").select("*").execute()
lista_produtos = [p["nome"] for p in produtos_res.data]

# Lojas
lojas_res = supabase.table("lojas_base").select("*").execute()
lista_lojas = [l["nome"] for l in lojas_res.data]

# Promotores
promotores_res = supabase.table("promotores_base").select("*").execute()
lista_promotores = [p["nome"] for p in promotores_res.data]

# =========================
# 🔹 DADOS DA VISITA
# =========================

st.subheader("🧾 Dados da Visita")

st.write("📅 Data:", datetime.now().strftime("%d/%m/%Y %H:%M"))

visitador = st.selectbox("Promotor", lista_promotores)
loja = st.selectbox("Loja", lista_lojas)
observacao = st.text_area("Observações")

# =========================
# 🔹 PRODUTOS
# =========================

st.subheader("🧃 Produtos")

qtd_produtos = st.number_input("Quantidade de produtos", 1, 10, 1)

produtos_input = []

for i in range(qtd_produtos):
    st.markdown("---")
    st.markdown(f"### Produto {i+1}")

    nome = st.selectbox(
        f"Produto {i}",
        lista_produtos,
        key=f"produto_{i}"
    )

    col1, col2 = st.columns(2)

    with col1:
        v7 = st.number_input(f"≤ 7 dias", min_value=0, step=1, key=f"v7_{i}")
        v15 = st.number_input(f"≤ 15 dias", min_value=0, step=1, key=f"v15_{i}")

    with col2:
        v30 = st.number_input(f"≤ 30 dias", min_value=0, step=1, key=f"v30_{i}")
        vmais = st.number_input(f"> 30 dias", min_value=0, step=1, key=f"vmais_{i}")

    # 🔥 cálculo automático
    estoque = v7 + v15 + v30 + vmais

    st.metric("📦 Estoque total", estoque)

    # 🔴 alerta rápido
    if v7 > 0:
        st.warning(f"⚠️ {v7} unidades vencendo em até 7 dias!")

    produtos_input.append({
        "produto": nome,
        "estoque": estoque,
        "venc_7": v7,
        "venc_15": v15,
        "venc_30": v30,
        "venc_mais": vmais
    })

# =========================
# 🔹 SALVAR
# =========================

if st.button("💾 Salvar Visita"):

    if not visitador or not loja:
        st.error("Preencha promotor e loja!")
    else:
        try:
            # 1. salvar visita
            res = supabase.table("visitas").insert({
                "visitador": visitador,
                "loja": loja,
                "observacao": observacao
            }).execute()

            visita_id = res.data[0]["id"]

            # 2. salvar produtos
            for p in produtos_input:
                supabase.table("produtos").insert({
                    "visita_id": visita_id,
                    "produto": p["produto"],
                    "estoque": p["estoque"],
                    "venc_7": p["venc_7"],
                    "venc_15": p["venc_15"],
                    "venc_30": p["venc_30"],
                    "venc_mais": p["venc_mais"]
                }).execute()

            st.success("✅ Visita salva com sucesso!")

        except Exception as e:
            st.error(f"Erro ao salvar: {e}")