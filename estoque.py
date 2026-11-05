"""
CRUD de controle de estoque no terminal com Python + MongoDB Atlas.
Foco: operacoes do MongoDB (insert, find, update, delete, filtros e indices).
"""
import os
from datetime import datetime

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError

# ---------------------------------------------------------------
# CONEXAO COM O MONGODB ATLAS
# ---------------------------------------------------------------
load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")

if not MONGO_URL:
    raise ValueError("MONGO_URL nao encontrada no arquivo .env")

client = MongoClient(MONGO_URL)

# Testar conexao
client.admin.command("ping")

print("Conectado ao MongoDB Atlas!")

db = client["loja"]
produtos = db["produtos"]

# Indice unico
produtos.create_index("codigo", unique=True)

# ---------------------------------------------------------------
# FUNCOES AUXILIARES
# ---------------------------------------------------------------
def ler_numero(msg, tipo=float):
    while True:
        try:
            return tipo(input(msg).replace(",", "."))
        except ValueError:
            print("Valor invalido, tente de novo.")


def mostrar(lista):
    lista = list(lista)
    if not lista:
        print("\nNenhum produto encontrado.")
        return
    print(f"\n{'CODIGO':<10}{'NOME':<25}{'CATEGORIA':<15}{'QTD':<6}{'PRECO':>10}")
    print("-" * 66)
    for p in lista:
        print(f"{p['codigo']:<10}{p['nome']:<25}{p['categoria']:<15}"
              f"{p['quantidade']:<6}{p['preco']:>10.2f}")
    print(f"\nTotal: {len(lista)} produto(s)")


# ---------------------------------------------------------------
# CREATE - cadastrar
# ---------------------------------------------------------------
def cadastrar():
    print("\n--- CADASTRAR PRODUTO ---")
    produto = {
        "codigo": input("Codigo: ").strip().upper(),
        "nome": input("Nome: ").strip(),
        "categoria": input("Categoria: ").strip(),
        "quantidade": ler_numero("Quantidade: ", int),
        "preco": ler_numero("Preco: R$ "),
        "criado_em": datetime.now(),
    }
    try:
        resultado = produtos.insert_one(produto)
        print(f"Produto cadastrado! _id: {resultado.inserted_id}")
    except DuplicateKeyError:
        print("Ja existe um produto com esse codigo.")


# ---------------------------------------------------------------
# READ - consultar (com filtros)
# ---------------------------------------------------------------
def listar_todos():
    mostrar(produtos.find().sort("nome", 1))


def consultar_com_filtros():
    print("\n--- CONSULTAS COM FILTROS ---")
    print("1 - Buscar por codigo")
    print("2 - Buscar por nome (contem texto)")
    print("3 - Filtrar por categoria")
    print("4 - Estoque baixo (quantidade menor que X)")
    print("5 - Faixa de preco (entre min e max)")
    op = input("Escolha: ").strip()

    if op == "1":
        codigo = input("Codigo: ").strip().upper()
        mostrar(produtos.find({"codigo": codigo}))

    elif op == "2":
        texto = input("Nome contem: ").strip()
        # $regex com $options "i" = ignora maiusculas/minusculas
        mostrar(produtos.find({"nome": {"$regex": texto, "$options": "i"}}))

    elif op == "3":
        categoria = input("Categoria: ").strip()
        mostrar(produtos.find({"categoria": {"$regex": f"^{categoria}$", "$options": "i"}}))

    elif op == "4":
        limite = ler_numero("Quantidade menor que: ", int)
        # $lt = menor que
        mostrar(produtos.find({"quantidade": {"$lt": limite}}).sort("quantidade", 1))

    elif op == "5":
        minimo = ler_numero("Preco minimo: ")
        maximo = ler_numero("Preco maximo: ")
        # $gte = maior ou igual / $lte = menor ou igual
        mostrar(produtos.find({"preco": {"$gte": minimo, "$lte": maximo}}).sort("preco", 1))

    else:
        print("Opcao invalida.")


# ---------------------------------------------------------------
# UPDATE - atualizar
# ---------------------------------------------------------------
def atualizar():
    print("\n--- ATUALIZAR PRODUTO ---")
    codigo = input("Codigo do produto: ").strip().upper()
    if not produtos.find_one({"codigo": codigo}):
        print("Produto nao encontrado.")
        return

    print("1 - Alterar preco")
    print("2 - Alterar nome")
    print("3 - Entrada de estoque (somar)")
    print("4 - Saida de estoque (subtrair)")
    op = input("Escolha: ").strip()

    if op == "1":
        novo = ler_numero("Novo preco: R$ ")
        produtos.update_one({"codigo": codigo}, {"$set": {"preco": novo}})
    elif op == "2":
        novo = input("Novo nome: ").strip()
        produtos.update_one({"codigo": codigo}, {"$set": {"nome": novo}})
    elif op == "3":
        qtd = ler_numero("Quantidade que entrou: ", int)
        # $inc incrementa o valor atual
        produtos.update_one({"codigo": codigo}, {"$inc": {"quantidade": qtd}})
    elif op == "4":
        qtd = ler_numero("Quantidade que saiu: ", int)
        # So atualiza se houver estoque suficiente (filtro $gte)
        r = produtos.update_one(
            {"codigo": codigo, "quantidade": {"$gte": qtd}},
            {"$inc": {"quantidade": -qtd}},
        )
        if r.modified_count == 0:
            print("Estoque insuficiente.")
            return
    else:
        print("Opcao invalida.")
        return

    produtos.update_one({"codigo": codigo}, {"$set": {"atualizado_em": datetime.now()}})
    print("Produto atualizado!")


# ---------------------------------------------------------------
# DELETE - excluir
# ---------------------------------------------------------------
def excluir():
    print("\n--- EXCLUIR PRODUTO ---")
    codigo = input("Codigo do produto: ").strip().upper()
    confirma = input(f"Excluir {codigo}? (s/n): ").lower()
    if confirma == "s":
        r = produtos.delete_one({"codigo": codigo})
        print("Produto excluido!" if r.deleted_count else "Produto nao encontrado.")
    else:
        print("Cancelado.")


# ---------------------------------------------------------------
# MENU
# ---------------------------------------------------------------
def menu():
    while True:
        print("\n===== CONTROLE DE ESTOQUE =====")
        print("1 - Cadastrar produto")
        print("2 - Listar todos")
        print("3 - Consultar com filtros")
        print("4 - Atualizar produto")
        print("5 - Excluir produto")
        print("0 - Sair")
        op = input("Escolha: ").strip()

        if op == "1":
            cadastrar()
        elif op == "2":
            listar_todos()
        elif op == "3":
            consultar_com_filtros()
        elif op == "4":
            atualizar()
        elif op == "5":
            excluir()
        elif op == "0":
            print("Ate mais!")
            break
        else:
            print("Opcao invalida.")


if __name__ == "__main__":
    menu()
