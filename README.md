# 🍕 DeliveryPizzaria API

API RESTful desenvolvida com FastAPI para gerenciamento completo de pedidos de pizzaria, incluindo autenticação JWT, controle de usuários e administração de pedidos.

## 📋 Índice

- [Características](#-características)
- [Tecnologias](#-tecnologias)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Configuração](#-configuração)
- [Executando o Projeto](#-executando-o-projeto)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [API Endpoints](#-api-endpoints)
- [Autenticação](#-autenticação)
- [Modelos de Dados](#-modelos-de-dados)
- [Testes](#-testes)
- [Contribuindo](#-contribuindo)

## ✨ Características

- 🔐 **Autenticação JWT** com tokens de acesso e refresh
- 👥 **Sistema de usuários** com roles (admin/usuário comum)
- 🛒 **Gestão completa de pedidos** (criar, listar, atualizar, cancelar)
- 🍕 **Itens de pedido** com sabores, tamanhos e preços
- 💰 **Cálculo automático** de preço total dos pedidos
- 🔒 **Controle de permissões** (usuários só acessam seus próprios pedidos)
- 📊 **Status de pedidos** (PENDENTE, FINALIZADO, CANCELADO)
- 🔑 **Criptografia bcrypt** para senhas

## 🛠 Tecnologias

- **[FastAPI](https://fastapi.tiangolo.com/)** - Framework web moderno e rápido
- **[SQLAlchemy](https://www.sqlalchemy.org/)** - ORM para Python
- **[Pydantic](https://pydantic-docs.helpmanual.io/)** - Validação de dados
- **[python-jose](https://python-jose.readthedocs.io/)** - Implementação JWT
- **[bcrypt](https://github.com/pyca/bcrypt/)** - Hash de senhas
- **[SQLite](https://www.sqlite.org/)** - Banco de dados (desenvolvimento)
- **[Uvicorn](https://www.uvicorn.org/)** - Servidor ASGI

## 📦 Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)
- Git (opcional, para controle de versão)

## 🚀 Instalação

### 1. Clone o repositório (ou descompacte o projeto)

```bash
git clone https://github.com/seu-usuario/DeliveryPizzaria.git
cd DeliveryPizzaria
```

### 2. Crie um ambiente virtual

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

Se o arquivo `requirements.txt` não existir, instale manualmente:

```bash
pip install fastapi uvicorn sqlalchemy sqlalchemy-utils python-jose[cryptography] passlib[bcrypt] bcrypt python-dotenv pydantic
```

## ⚙️ Configuração

### 1. Configure as variáveis de ambiente

O projeto já possui um arquivo `.env` com as configurações padrão:

```env
SECRET_KEY=yPPA0/v2I9nr3LfCDL4dWaz0XmUdr6NnFCZxME9ygQc=
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**⚠️ IMPORTANTE:** Para produção, gere uma nova SECRET_KEY:

```python
import secrets
print(secrets.token_urlsafe(32))
```

### 2. Crie o banco de dados

Execute o seguinte comando Python para criar as tabelas:

```python
python -c "from models import Base, db; Base.metadata.create_all(bind=db)"
```

Ou crie um arquivo `create_db.py`:

```python
from models import Base, db

# Criar todas as tabelas
Base.metadata.create_all(bind=db)
print("✅ Banco de dados criado com sucesso!")
```

Execute:
```bash
python create_db.py
```

## 🏃 Executando o Projeto

### Modo Desenvolvimento (com reload automático)

```bash
uvicorn main:app --reload
```

### Modo Produção

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

A API estará disponível em:
- **URL Base:** http://127.0.0.1:8000
- **Documentação Interativa (Swagger):** http://127.0.0.1:8000/docs
- **Documentação Alternativa (ReDoc):** http://127.0.0.1:8000/redoc

## 📁 Estrutura do Projeto

```
DeliveryPizzaria/
│
├── main.py                 # Entrada compatível para uvicorn main:app
├── app/
│   ├── core/               # Configurações, JWT e hash de senha
│   ├── domain/             # Entidades, contratos e exceções
│   ├── application/        # Casos de uso de auth e pedidos
│   ├── infrastructure/     # SQLAlchemy, sessão, ORM e repositories
│   └── presentation/       # Rotas FastAPI, schemas e dependencies
├── tests/                  # Testes de integração da API
├── models.py               # Fachada de compatibilidade
├── schemas.py              # Fachada de compatibilidade
├── auth_routes.py          # Fachada de compatibilidade
├── order_routes.py         # Fachada de compatibilidade
├── dependencies.py         # Fachada de compatibilidade
├── .env                    # Variáveis de ambiente (não versionar!)
├── requirements.txt        # Dependências do projeto
├── .gitignore             # Arquivos ignorados pelo Git
├── README.md              # Este arquivo
└── banco.db               # Banco de dados SQLite (criado automaticamente)
```

## 📡 API Endpoints

### 🔐 Autenticação (`/auth`)

| Método | Endpoint | Descrição | Autenticação |
|--------|----------|-----------|--------------|
| `GET` | `/auth/` | Rota padrão de autenticação | ❌ |
| `POST` | `/auth/criar_conta` | Criar nova conta de usuário | ❌ |
| `POST` | `/auth/login` | Login com email e senha | ❌ |
| `POST` | `/auth/login-form` | Login via formulário OAuth2 | ❌ |
| `GET` | `/auth/refresh` | Renovar token de acesso | ✅ |

### 🍕 Pedidos (`/pedidos`)

**Todas as rotas requerem autenticação JWT**

| Método | Endpoint | Descrição | Permissão |
|--------|----------|-----------|-----------|
| `POST` | `/pedidos/` | Criar novo pedido | Usuário |
| `GET` | `/pedidos/` | Listar todos os pedidos | Admin |
| `GET` | `/pedidos/listar/pedidos_usuario` | Listar pedidos do usuário logado | Usuário |
| `GET` | `/pedidos/({id_pedido})` | Visualizar detalhes de um pedido | Dono/Admin |
| `PATCH` | `/pedidos/adicionar_item/{id_pedido}` | Adicionar item ao pedido | Dono/Admin |
| `DELETE` | `/pedidos/{id_item_pedido}` | Remover item do pedido | Dono/Admin |
| `PATCH` | `/pedidos/cancelar/{id_pedido}` | Cancelar pedido | Dono/Admin |
| `PATCH` | `/pedidos/finalizar/{id_pedido}` | Finalizar pedido | Dono/Admin |

## 🔑 Autenticação

A API utiliza **JWT (JSON Web Tokens)** para autenticação.

### Como autenticar:

1. **Criar conta:**
```bash
curl -X POST "http://127.0.0.1:8000/auth/criar_conta" \
  -H "Content-Type: application/json" \
  -d '{
    "nome": "João Silva",
    "email": "joao@email.com",
    "senha": "senha123",
    "ativo": true,
    "admin": false
  }'
```

2. **Fazer login:**
```bash
curl -X POST "http://127.0.0.1:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "joao@email.com",
    "senha": "senha123"
  }'
```

**Resposta:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer"
}
```

3. **Usar o token nas requisições:**
```bash
curl -X GET "http://127.0.0.1:8000/pedidos/" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Usando a documentação interativa (Swagger):

1. Acesse http://127.0.0.1:8000/docs
2. Clique no botão **"Authorize"** 🔓
3. Digite: `Bearer SEU_TOKEN_AQUI`
4. Clique em **"Authorize"** e depois **"Close"**
5. Agora você pode testar os endpoints protegidos!

## 📊 Modelos de Dados

### Usuario
```python
{
  "id": int,
  "nome": str,
  "email": str,
  "senha": str (hash),
  "ativo": bool,
  "admin": bool
}
```

### Pedido
```python
{
  "id": int,
  "status": str,  # PENDENTE, CANCELADO, FINALIZADO
  "usuario": int,  # ID do usuário
  "preco": float,
  "itens": List[ItensPedidos]
}
```

### ItensPedidos
```python
{
  "id": int,
  "quantidade": int,
  "sabor": str,
  "tamanho": str,
  "preco_unitario": float,
  "pedido": int  # ID do pedido
}
```

## 🧪 Testes

Execute a suíte automatizada:

```bash
python -m pytest
```

### Exemplo de fluxo completo:

```python
# 1. Criar conta
POST /auth/criar_conta
{
  "nome": "Maria",
  "email": "maria@email.com",
  "senha": "senha123"
}

# 2. Fazer login
POST /auth/login
{
  "email": "maria@email.com",
  "senha": "senha123"
}

# 3. Criar pedido (com token)
POST /pedidos/
{
  "usuario": 1
}

# 4. Adicionar item ao pedido
PATCH /pedidos/adicionar_item/1
{
  "quantidade": 2,
  "sabor": "Calabresa",
  "tamanho": "Grande",
  "preco_unitario": 45.00
}

# 5. Visualizar pedido
GET /pedidos/1

# 6. Finalizar pedido
PATCH /pedidos/finalizar/1
```

## 🔒 Segurança

- ✅ Senhas criptografadas com bcrypt
- ✅ Tokens JWT com expiração configurável
- ✅ Truncagem automática de senhas para 72 bytes (limite bcrypt)
- ✅ Controle de permissões por rota
- ✅ Validação de dados com Pydantic
- ⚠️ **IMPORTANTE:** Nunca comite o arquivo `.env` com dados sensíveis

## 📝 Gerando requirements.txt

Para gerar o arquivo de dependências:

```bash
pip freeze > requirements.txt
```

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto é livre para uso educacional e comercial.

## 👨‍💻 Autor

Desenvolvido como projeto de aprendizado FastAPI + SQLAlchemy.

## 📞 Suporte

Para reportar bugs ou sugerir melhorias, abra uma **Issue** no repositório.

---

⭐ Se este projeto foi útil, considere dar uma estrela!
