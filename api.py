
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from supabase import create_client

# Ligação ao Supabase
url = os.environ["SUPABASE_URL"]
chave = os.environ["SUPABASE_KEY"]

supabase = create_client(url, chave)

# Criar API
app = FastAPI(title="Compras da Família")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Estrutura dos pedidos
class Compra(BaseModel):
    produto: str
    quantidade: int = Field(gt=0)
    adicionado_por: str

# Modelo para atualizar o estado de compra
class AtualizarCompra(BaseModel):
    comprado: bool

# Página inicial
@app.get("/")
def inicio():
    return {
        "mensagem": "Bem-vinda à API Compras da Família!",
        "estado": "A funcionar"
    }

# Abrir aplicação visual
@app.get("/app")
def abrir_aplicacao():
    return FileResponse("index.html")

# Consultar compras
@app.get("/compras")
def consultar_compras():
    resposta = (
        supabase.table("compras_familia_supermercado")
        .select("*")
        .execute()
    )
    return resposta.data

# Adicionar compras
@app.post("/compras")
def adicionar_compra(compra: Compra):

    if compra.adicionado_por not in ["Pai", "Mãe", "Diogo", "Inês"]:
        raise HTTPException(
            status_code=400,
            detail="Nome inválido"
        )

    dados = {
        "produto": compra.produto.strip(),
        "quantidade": compra.quantidade,
        "comprado": False,
        "adicionado_por": compra.adicionado_por
    }

    if not dados["produto"]:
        raise HTTPException(
            status_code=400,
            detail="O produto é obrigatório"
        )

    resposta = (
        supabase.table("compras_familia_supermercado")
        .insert(dados)
        .execute()
    )

    return resposta.data

# Eliminar um produto
@app.delete("/compras/{id}")
def eliminar_compra(id: int):

    resposta = (
        supabase.table("compras_familia_supermercado")
        .delete()
        .eq("id", id)
        .execute()
    )

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado"
        )

    return {
        "mensagem": "Produto eliminado com sucesso!",
        "dados": resposta.data
    }

# Atualizar estado de compra
@app.patch("/compras/{id}")
def atualizar_compra(id: int, atualizacao: AtualizarCompra):

    resposta = (
        supabase.table("compras_familia_supermercado")
        .update({"comprado": atualizacao.comprado})
        .eq("id", id)
        .execute()
    )

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado"
        )

    return {
        "mensagem": "Estado do produto atualizado!",
        "dados": resposta.data
    }
