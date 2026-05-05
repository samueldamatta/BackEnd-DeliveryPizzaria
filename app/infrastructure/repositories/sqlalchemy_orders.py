from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app.domain.entities import Order, OrderItem, OrderStatus
from app.infrastructure.database.models import OrderItemModel, OrderModel
from app.infrastructure.repositories.mappers import order_item_to_domain, order_to_domain


class SQLAlchemyOrderRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, user_id: int) -> Order:
        model = OrderModel(
            usuario=user_id,
            status=OrderStatus.PENDING.value,
            preco=0,
        )
        self.session.add(model)
        self.session.flush()
        return order_to_domain(model)

    def get_by_id(self, order_id: int) -> Order | None:
        model = self._get_model(order_id)
        return order_to_domain(model) if model else None

    def list_all(self) -> list[Order]:
        models = (
            self.session.query(OrderModel)
            .options(selectinload(OrderModel.itens))
            .all()
        )
        return [order_to_domain(model) for model in models]

    def list_by_user(self, user_id: int) -> list[Order]:
        models = (
            self.session.query(OrderModel)
            .options(selectinload(OrderModel.itens))
            .filter(OrderModel.usuario == user_id)
            .all()
        )
        return [order_to_domain(model) for model in models]

    def add_item(self, order_id: int, item: OrderItem) -> tuple[Order, OrderItem]:
        model = self._get_model(order_id)
        item_model = OrderItemModel(
            quantidade=item.quantidade,
            sabor=item.sabor,
            tamanho=item.tamanho,
            preco_unitario=item.preco_unitario,
            pedido=order_id,
        )
        self.session.add(item_model)
        self.session.flush()
        self._recalculate_total(model)
        self.session.flush()
        model = self._get_model(order_id)
        return order_to_domain(model), order_item_to_domain(item_model)

    def get_by_item_id(self, item_id: int) -> tuple[Order, OrderItem] | None:
        item_model = (
            self.session.query(OrderItemModel)
            .filter(OrderItemModel.id == item_id)
            .first()
        )
        if not item_model:
            return None

        order_model = self._get_model(item_model.pedido)
        return order_to_domain(order_model), order_item_to_domain(item_model)

    def remove_item(self, item_id: int) -> tuple[Order, OrderItem] | None:
        item_model = (
            self.session.query(OrderItemModel)
            .filter(OrderItemModel.id == item_id)
            .first()
        )
        if not item_model:
            return None

        order_model = self._get_model(item_model.pedido)
        removed_item = order_item_to_domain(item_model)
        self.session.delete(item_model)
        self.session.flush()
        self._recalculate_total(order_model)
        self.session.flush()
        self.session.expire(order_model, ["itens"])
        order_model = self._get_model(order_model.id)
        return order_to_domain(order_model), removed_item

    def set_status(self, order_id: int, status: str) -> Order | None:
        model = self._get_model(order_id)
        if not model:
            return None
        model.status = status
        self.session.flush()
        return order_to_domain(model)

    def _get_model(self, order_id: int) -> OrderModel | None:
        return (
            self.session.query(OrderModel)
            .options(selectinload(OrderModel.itens))
            .filter(OrderModel.id == order_id)
            .first()
        )

    def _recalculate_total(self, order: OrderModel) -> None:
        total = (
            self.session.query(
                func.coalesce(
                    func.sum(OrderItemModel.preco_unitario * OrderItemModel.quantidade),
                    0,
                )
            )
            .filter(OrderItemModel.pedido == order.id)
            .scalar()
        )
        order.preco = float(total or 0)
