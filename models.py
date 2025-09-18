from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Cliente(Base):
    __tablename__ = "clientes"
    id = Column(Integer, primary_key=True)
    nome = Column(String(120), nullable=False)
    email = Column(String(120), unique=True)
    criado_em = Column(TIMESTAMP, nullable=False, server_default=func.now())
    pedidos = relationship("Pedido", back_populates="cliente")

class Produto(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True)
    nome = Column(String(120), nullable=False)
    preco = Column(Numeric(10,2), nullable=False)
    estoque = Column(Integer, nullable=False, default=0)
    criado_em = Column(TIMESTAMP, nullable=False, server_default=func.now())

class Pedido(Base):
    __tablename__ = "pedidos"
    id = Column(Integer, primary_key=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id", ondelete="RESTRICT"), nullable=False)
    criado_em = Column(TIMESTAMP, nullable=False, server_default=func.now())
    total = Column(Numeric(12,2), nullable=False, default=0)
    cliente = relationship("Cliente", back_populates="pedidos")
    itens = relationship("ItemPedido", back_populates="pedido", cascade="all, delete-orphan")

class ItemPedido(Base):
    __tablename__ = "itens_pedido"
    id = Column(Integer, primary_key=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id", ondelete="CASCADE"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id", ondelete="RESTRICT"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco_unit = Column(Numeric(10,2), nullable=False)
    pedido = relationship("Pedido", back_populates="itens")
