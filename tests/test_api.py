import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.infrastructure.database.base import Base
from app.infrastructure.database import models
from app.main import create_app
from app.presentation.api.dependencies import pegar_sessao


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    Base.metadata.create_all(bind=engine)

    app = create_app()

    def override_session():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[pegar_sessao] = override_session

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)


def create_user(client, email, password="senha123", admin=False):
    payload = {
        "nome": email.split("@")[0],
        "email": email,
        "senha": password,
        "telefone": "11999999999",
        "ativo": True,
        "admin": admin,
    }
    return client.post("/auth/criar_conta", json=payload)


def login(client, email, password="senha123"):
    response = client.post(
        "/auth/login",
        json={"email": email, "senha": password},
    )
    return response.json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_create_account_and_block_duplicate_email(client):
    response = create_user(client, "user@email.com")
    assert response.status_code == 200
    assert response.json() == {
        "mensagem": "usuario cadastrado com sucesso user@email.com"
    }

    duplicate = create_user(client, "user@email.com")
    assert duplicate.status_code == 400
    assert duplicate.json()["detail"] == "E-mail do usuário já cadastrado"


def test_login_valid_and_invalid(client):
    create_user(client, "user@email.com")

    valid = client.post(
        "/auth/login",
        json={"email": "user@email.com", "senha": "senha123"},
    )
    assert valid.status_code == 200
    assert valid.json()["token_type"] == "Bearer"
    assert valid.json()["access_token"]
    assert valid.json()["refresh_token"]

    invalid = client.post(
        "/auth/login",
        json={"email": "user@email.com", "senha": "errada"},
    )
    assert invalid.status_code == 400
    assert invalid.json()["detail"] == "E-mail ou senha inválidos"


def test_refresh_with_valid_token(client):
    create_user(client, "user@email.com")
    token = login(client, "user@email.com")

    response = client.get("/auth/refresh", headers=auth_headers(token))

    assert response.status_code == 200
    assert response.json()["token_type"] == "Bearer"
    assert response.json()["access_token"]


def test_create_order_add_and_remove_item_updates_total(client):
    create_user(client, "user@email.com")
    token = login(client, "user@email.com")

    created = client.post(
        "/pedidos/",
        json={"usuario": 1, "itens": []},
        headers=auth_headers(token),
    )
    assert created.status_code == 200
    assert created.json()["mensagem"] == "Pedido criado com sucesso. ID do pedido: 1"

    added = client.patch(
        "/pedidos/adicionar_item/1",
        json={
            "quantidade": 2,
            "sabor": "calabresa",
            "tamanho": "grande",
            "preco_unitario": 35.5,
        },
        headers=auth_headers(token),
    )
    assert added.status_code == 200
    assert added.json()["item_pedido"] == 1
    assert added.json()["preco_total_pedido"] == 71.0

    removed = client.delete("/pedidos/1", headers=auth_headers(token))
    assert removed.status_code == 200
    assert removed.json()["preco_total_pedido"] == 0.0
    assert removed.json()["itens_pedido"] == []


def test_cancel_and_finish_order_as_owner(client):
    create_user(client, "user@email.com")
    token = login(client, "user@email.com")
    client.post(
        "/pedidos/",
        json={"usuario": 1, "itens": []},
        headers=auth_headers(token),
    )

    canceled = client.patch("/pedidos/cancelar/1", headers=auth_headers(token))
    assert canceled.status_code == 200
    assert canceled.json()["pedido"]["status"] == "CANCELADO"

    finished = client.patch("/pedidos/finalizar/1", headers=auth_headers(token))
    assert finished.status_code == 200
    assert finished.json()["pedido"]["status"] == "FINALIZADO"


def test_block_common_user_from_another_users_order(client):
    create_user(client, "owner@email.com")
    create_user(client, "intruder@email.com")
    owner_token = login(client, "owner@email.com")
    intruder_token = login(client, "intruder@email.com")
    client.post(
        "/pedidos/",
        json={"usuario": 1, "itens": []},
        headers=auth_headers(owner_token),
    )

    response = client.patch(
        "/pedidos/cancelar/1",
        headers=auth_headers(intruder_token),
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Você não tem permissão para cancelar este pedido"


def test_order_details_allow_owner_and_block_other_user(client):
    create_user(client, "owner@email.com")
    create_user(client, "intruder@email.com")
    owner_token = login(client, "owner@email.com")
    intruder_token = login(client, "intruder@email.com")
    client.post(
        "/pedidos/",
        json={"usuario": 1, "itens": []},
        headers=auth_headers(owner_token),
    )

    allowed = client.get("/pedidos/(1)", headers=auth_headers(owner_token))
    assert allowed.status_code == 200
    assert allowed.json()["quantidade_itens"] == 0

    denied = client.get("/pedidos/(1)", headers=auth_headers(intruder_token))
    assert denied.status_code == 401
    assert denied.json()["detail"] == "Você não tem permissão para ver este pedido"


def test_admin_can_list_all_orders(client):
    create_user(client, "user@email.com")
    create_user(client, "admin@email.com", admin=True)
    user_token = login(client, "user@email.com")
    admin_token = login(client, "admin@email.com")
    client.post(
        "/pedidos/",
        json={"usuario": 1, "itens": []},
        headers=auth_headers(user_token),
    )

    denied = client.get("/pedidos/", headers=auth_headers(user_token))
    assert denied.status_code == 401

    allowed = client.get("/pedidos/", headers=auth_headers(admin_token))
    assert allowed.status_code == 200
    assert len(allowed.json()["pedidos"]) == 1
