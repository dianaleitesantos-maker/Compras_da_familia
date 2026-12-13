
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Compras da Família Pereira",
    page_icon="🐈‍⬛",
    layout="centered"
)

# Identidade visual
st.markdown("""
<style>
.stApp {
    background-color: #D99A28;
}

[data-testid="stHeader"] {
    background-color: transparent;
}

h1, h2, h3, p, label {
    color: #543315;
}

.stButton > button {
    background-color: #A85F08;
    color: white;
    border-radius: 12px;
    border: none;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #854900;
    color: white;
}

[data-testid="stForm"] {
    background-color: #FFF5DF;
    padding: 20px;
    border-radius: 16px;
}
</style>
""", unsafe_allow_html=True)

# Ligação ao Supabase
@st.cache_resource
def ligar_supabase():
    url = st.secrets["SUPABASE_URL"]
    chave = st.secrets["SUPABASE_KEY"]
    return create_client(url, chave)

supabase = ligar_supabase()

TABELA = "compras_familia_supermercado"

st.image("Lista de Compras da Família Pereira.png", use_container_width=True)

st.title("🛒 Compras da Família Pereira")
st.write("💛 A nossa lista de compras partilhada.")

# Adicionar produtos
st.subheader("Adicionar produto")

with st.form("form_compras"):

    produto = st.text_input("Nome do produto")

    quantidade = st.number_input(
        "Quantidade",
        min_value=1,
        step=1
    )

    pessoa = st.selectbox(
        "Quem está a adicionar?",
        ["Pai", "Mãe", "Diogo", "Inês"]
    )

    adicionar = st.form_submit_button("Adicionar produto")

    if adicionar:
        if produto.strip():
            try:
                supabase.table(TABELA).insert({
                    "produto": produto.strip(),
                    "quantidade": quantidade,
                    "comprado": False,
                    "adicionado_por": pessoa
                }).execute()

                st.success("Produto adicionado com sucesso!")
                st.rerun()

            except Exception as erro:
                st.error(f"Erro ao adicionar produto: {erro}")
        else:
            st.warning("Escreve o nome do produto.")


# Consultar lista
st.divider()
st.subheader("Lista de compras")

try:
    resposta = (
        supabase.table(TABELA)
        .select("*")
        .order("id", desc=True)
        .execute()
    )

    compras = resposta.data

    if compras:

        for compra in compras:

            col1, col2, col3 = st.columns([3, 1, 1])

            with col1:
                st.write(
                    f"**{compra['produto']}** — "
                    f"Quantidade: {compra['quantidade']}"
                )

                st.caption(
                    f"Adicionado por: {compra['adicionado_por']}"
                )

            with col2:
                chave = f"comprado_{compra['id']}"

                def atualizar_compra(
                    id_compra=compra["id"],
                    chave_checkbox=chave
                ):
                    supabase.table(TABELA).update({
                        "comprado": st.session_state[chave_checkbox]
                    }).eq("id", id_compra).execute()

                st.checkbox(
                    "Comprado",
                    value=bool(compra.get("comprado", False)),
                    key=chave,
                    on_change=atualizar_compra
                )

            with col3:
                if st.button("🗑️ Apagar", key=f"apagar_{compra['id']}"):
                    supabase.table(TABELA).delete().eq(
                        "id", compra["id"]
                    ).execute()

                    st.rerun()

            st.divider()

    else:
        st.info("Ainda não existem produtos na lista.")

except Exception as erro:
    st.error(f"Erro ao consultar a lista: {erro}")


