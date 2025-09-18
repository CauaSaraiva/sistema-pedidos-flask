import os
from decimal import Decimal
from flask import Flask, request, jsonify
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from models import Base, Cliente, Produto, Pedido, ItemPedido

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL não configurada. Defina a variável de ambiente.")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

app = Flask(__name__)

@app.get("/")
def root():
    return jsonify({"ok": True, "msg": "API - Sistema de Pedidos (Flask + Postgres)"}), 200

# -------- Clientes --------
@app.post("/clientes")
def criar_cliente():
    data = request.get_json()
    with SessionLocal() as s:
        c = Cliente(nome=data["nome"], email=data.get("email"))
        s.add(c); s.commit(); s.refresh(c)
        return jsonify({"id": c.id, "nome": c.nome, "email": c.email}), 201

@app.get("/clientes")
def listar_clientes():
    with SessionLocal() as s:
        clientes = s.query(Cliente).all()
        return jsonify([{"id": c.id, "nome": c.nome, "email": c.email} for c in clientes])

@app.put("/clientes/<int:cliente_id>")
def atualizar_cliente(cliente_id):
    data = request.get_json()
    with SessionLocal() as s:
        c = s.get(Cliente, cliente_id)
        if not c: return jsonify({"erro": "Cliente não encontrado"}), 404
        c.nome = data.get("nome", c.nome)
        c.email = data.get("email", c.email)
        s.commit()
        return jsonify({"id": c.id, "nome": c.nome, "email": c.email})

@app.delete("/clientes/<int:cliente_id>")
def apagar_cliente(cliente_id):
    with SessionLocal() as s:
        c = s.get(Cliente, cliente_id)
        if not c: return jsonify({"erro": "Cliente não encontrado"}), 404
        s.delete(c); s.commit()
        return jsonify({"msg": "Cliente removido"})

# -------- Produtos --------
@app.post("/produtos")
def criar_produto():
    data = request.get_json()
    with SessionLocal() as s:
        p = Produto(nome=data["nome"], preco=Decimal(str(data["preco"])), estoque=int(data.get("estoque", 0)))
        s.add(p); s.commit(); s.refresh(p)
        return jsonify({"id": p.id, "nome": p.nome, "preco": str(p.preco), "estoque": p.estoque}), 201

@app.get("/produtos")
def listar_produtos():
    with SessionLocal() as s:
        produtos = s.query(Produto).all()
        return jsonify([{"id": p.id, "nome": p.nome, "preco": str(p.preco), "estoque": p.estoque} for p in produtos])

@app.put("/produtos/<int:produto_id>")
def atualizar_produto(produto_id):
    data = request.get_json()
    with SessionLocal() as s:
        p = s.get(Produto, produto_id)
        if not p: return jsonify({"erro": "Produto não encontrado"}), 404
        if "nome" in data: p.nome = data["nome"]
        if "preco" in data: p.preco = Decimal(str(data["preco"]))
        if "estoque" in data: p.estoque = int(data["estoque"])
        s.commit()
        return jsonify({"id": p.id, "nome": p.nome, "preco": str(p.preco), "estoque": p.estoque})

@app.delete("/produtos/<int:produto_id>")
def apagar_produto(produto_id):
    with SessionLocal() as s:
        p = s.get(Produto, produto_id)
        if not p: return jsonify({"erro": "Produto não encontrado"}), 404
        s.delete(p); s.commit()
        return jsonify({"msg": "Produto removido"})

# -------- Pedidos & Itens --------
@app.post("/pedidos")
def criar_pedido():
    data = request.get_json()
    with SessionLocal() as s:
        cliente = s.get(Cliente, int(data["cliente_id"]))
        if not cliente: return jsonify({"erro": "Cliente inválido"}), 400
        ped = Pedido(cliente_id=cliente.id, total=Decimal("0"))
        s.add(ped); s.commit(); s.refresh(ped)
        return jsonify({"id": ped.id, "cliente_id": ped.cliente_id, "total": str(ped.total)}), 201

@app.post("/pedidos/<int:pedido_id>/itens")
def adicionar_item(pedido_id):
    data = request.get_json()
    with SessionLocal() as s:
        ped = s.get(Pedido, pedido_id)
        if not ped: return jsonify({"erro": "Pedido não encontrado"}), 404
        prod = s.get(Produto, int(data["produto_id"]))
        if not prod: return jsonify({"erro": "Produto inválido"}), 400
        qtd = int(data["quantidade"])
        if prod.estoque < qtd:
            return jsonify({"erro": "Estoque insuficiente"}), 400
        item = ItemPedido(
            pedido_id=ped.id,
            produto_id=prod.id,
            quantidade=qtd,
            preco_unit=prod.preco
        )
        prod.estoque -= qtd
        s.add(item); s.flush()

        total = s.execute(text("SELECT COALESCE(SUM(subtotal),0) FROM itens_pedido WHERE pedido_id = :pid"), {"pid": ped.id}).scalar()
        if total is None:
            total = Decimal("0")
        ped.total = total
        s.commit(); s.refresh(ped)
        return jsonify({"pedido_id": ped.id, "total": str(ped.total)}), 201

@app.get("/pedidos/<int:pedido_id>")
def obter_pedido(pedido_id):
    with SessionLocal() as s:
        ped = s.get(Pedido, pedido_id)
        if not ped: return jsonify({"erro": "Pedido não encontrado"}), 404
        itens = s.query(ItemPedido).filter_by(pedido_id=ped.id).all()
        return jsonify({
            "id": ped.id,
            "cliente_id": ped.cliente_id,
            "total": str(ped.total),
            "itens": [
                {"id": it.id, "produto_id": it.produto_id, "quantidade": it.quantidade, "preco_unit": str(it.preco_unit)}
                for it in itens
            ]
        })

if __name__ == "__main__":
    # Execução local de desenvolvimento
    from flask import Flask
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
