# Sistema de Pedidos (Flask + PostgreSQL)

Pequeno sistema web (API) com **Clientes**, **Produtos**, **Pedidos** e **Itens do Pedido**. 
Cobre os critérios: **Hospedagem**, **URL**, **Prazos** e **Banco de Dados** (criação, tabelas, relacionamentos).

## 1) Rodar localmente (dev)

### Pré-requisitos
- Python 3.10+
- PostgreSQL (local ou remoto)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # edite DATABASE_URL
python app.py
# abra http://localhost:5000/
```

## 2) Banco de Dados
Crie um banco Postgres e rode o `schema.sql` (por psql, DBeaver etc.):

```bash
psql "$DATABASE_URL" -f schema.sql
```

## 3) Deploy (Render)
1. Suba este projeto para um repositório público no GitHub.
2. No Render, crie um **PostgreSQL** e copie a `DATABASE_URL`.
3. Cole a `DATABASE_URL` nas variáveis de ambiente do seu **Web Service**.
4. Crie um **Web Service** → conecte ao GitHub → deploy.
5. Use a URL pública (ex.: `https://seu-sistema.onrender.com`).

> Observação: se a `DATABASE_URL` vier com `postgres://`, o código converte para `postgresql://`.

## 4) Endpoints principais

- `GET /` → saúde da API
- `POST /clientes` → `{ "nome": "João", "email": "joao@exemplo.com" }`
- `GET /clientes`
- `PUT /clientes/<id>`
- `DELETE /clientes/<id>`

- `POST /produtos` → `{ "nome": "Camiseta PRF", "preco": 59.9, "estoque": 100 }`
- `GET /produtos`
- `PUT /produtos/<id>`
- `DELETE /produtos/<id>`

- `POST /pedidos` → `{ "cliente_id": 1 }`
- `POST /pedidos/<id>/itens` → `{ "produto_id": 1, "quantidade": 2 }`
- `GET /pedidos/<id>`

## 5) Testes rápidos (cURL)

```bash
curl -X POST $BASE_URL/clientes -H "Content-Type: application/json" -d '{"nome":"João","email":"joao@exemplo.com"}'
curl -X POST $BASE_URL/produtos -H "Content-Type: application/json" -d '{"nome":"Camiseta PRF","preco":59.9,"estoque":100}'
curl -X POST $BASE_URL/pedidos -H "Content-Type: application/json" -d '{"cliente_id":1}'
curl -X POST $BASE_URL/pedidos/1/itens -H "Content-Type: application/json" -d '{"produto_id":1,"quantidade":2}'
curl $BASE_URL/pedidos/1
```

## 6) Checklist para a avaliação

- [ ] URL pública funcional
- [ ] Formulário no Moodle enviado dentro do prazo
- [ ] `schema.sql` anexado
- [ ] Banco criado (print/descrição)
- [ ] Tabelas criadas (4)
- [ ] Relacionamentos corretos
- [ ] Demonstração CRUD + estoque/total
- [ ] README explica como rodar e deploy

## 7) Dicas de solução de problemas

- **Erro de conexão**: confirme `DATABASE_URL` e whitelist da hospedagem.
- **`postgres://`**: já convertemos para `postgresql://` no `app.py`.
- **Tabelas ausentes**: rode `psql "$DATABASE_URL" -f schema.sql`.
