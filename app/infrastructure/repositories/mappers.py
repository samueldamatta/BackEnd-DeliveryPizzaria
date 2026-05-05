from app.domain.entities import Order, OrderItem, User
from app.infrastructure.database.models import OrderItemModel, OrderModel, UserModel


def user_to_domain(model: UserModel) -> User:
    return User(
        id=model.id,
        nome=model.nome,
        email=model.email,
        senha=model.senha,
        telefone=model.telefone,
        ativo=model.ativo,
        admin=bool(model.admin),
    )


def order_item_to_domain(model: OrderItemModel) -> OrderItem:
    return OrderItem(
        id=model.id,
        quantidade=model.quantidade,
        sabor=model.sabor,
        tamanho=model.tamanho,
        preco_unitario=model.preco_unitario,
        pedido=model.pedido,
    )


def order_to_domain(model: OrderModel) -> Order:
    return Order(
        id=model.id,
        usuario=model.usuario,
        status=model.status,
        preco=model.preco or 0,
        itens=[order_item_to_domain(item) for item in model.itens],
    )
