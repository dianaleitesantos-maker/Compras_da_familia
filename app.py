
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Compras da Família",
    page_icon="🛒",
    layout="centered"
)

st.title("🛒 Compras da Família")
st.write("A nossa lista de compras partilhada.")

# Atualizar estado de compra através do PATCH
def atualizar_compra(id_compra, chave_checkbox):
    try:
        resposta = requests.patch(
            f"{API_URL}/compras/{id_compra}",
            json={
                "comprado": st.session_state[chave_checkbox]
            }
        )
        resposta.raise_for_status()

    except requests.exceptions.RequestException as erro:
        st.error(f"Erro ao atualizar produto: {erro}")


# Formulário para adicionar produtos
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

            dados = {
                "produto": produto,
                "quantidade": quantidade,
                "adicionado_por": pessoa
            }

            try:
                resposta = requests.post(
                    f"{API_URL}/compras",
                    json=dados
                )

                resposta.raise_for_status()

                st.success("Produto adicionado com sucesso!")
                st.rerun()

            except requests.exceptions.RequestException as erro:
                st.error(f"Erro ao adicionar produto: {erro}")

        else:
            st.warning("Escreve o nome do produto.")


# Consultar lista de compras
st.divider()
st.subheader("Lista de compras")

try:
    resposta = requests.get(f"{API_URL}/compras")
    resposta.raise_for_status()

    compras = resposta.json()

    if compras:

        for compra in compras:

            col1, col2 = st.columns([3, 1])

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

                st.checkbox(
                    "Comprado",
                    value=bool(compra.get("comprado", False)),
                    key=chave,
                    on_change=atualizar_compra,
                    args=(compra["id"], chave)
                )

            st.divider()

    else:
        st.info("Ainda não existem produtos na lista.")

except requests.exceptions.RequestException as erro:
    st.error(f"Erro ao consultar a lista: {erro}")
