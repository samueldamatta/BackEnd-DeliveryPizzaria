from __future__ import annotations

from dataclasses import dataclass

from app.domain.entities import Order, OrderItem, OrderStatus, User
from app.domain.exceptions import NotFoundError, UnauthorizedError
from app.domain.repositories import UnitOfWork


@dataclass
class CreateOrderInput:
    usuario: int


@dataclass
class AddOrderItemInput:
    quantidade: int
    sabor: str
    tamanho: str
    preco_unitario: float


class OrderUseCases:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_order(self, data: CreateOrderInput) -> Order:
        order = self.uow.orders.create(data.usuario)
        self.uow.commit()
        return order

    def list_all_orders(self, current_user: User) -> list[Order]:
        if not current_user.admin:
            raise UnauthorizedError("Apenas administradores podem listar todos os pedidos")
        return self.uow.orders.list_all()

    def list_user_orders(self, current_user: User) -> list[Order]:
        return self.uow.orders.list_by_user(current_user.id)

    def get_order_details(self, order_id: int, current_user: User) -> Order:
        order = self._get_order_or_raise(order_id)
        self._ensure_owner_or_admin(order, current_user, "ver este pedido")
        return order

    def add_item(
        self,
        order_id: int,
        data: AddOrderItemInput,
        current_user: User,
    ) -> tuple[Order, OrderItem]:
        order = self._get_order_or_raise(order_id)
        self._ensure_owner_or_admin(order, current_user, "adicionar itens a este pedido")
        item = OrderItem(
            quantidade=data.quantidade,
            sabor=data.sabor,
            tamanho=data.tamanho,
            preco_unitario=data.preco_unitario,
            pedido=order_id,
        )
        updated_order, created_item = self.uow.orders.add_item(order_id, item)
        self.uow.commit()
        return updated_order, created_item

    def remove_item(self, item_id: int, current_user: User) -> tuple[Order, OrderItem]:
        item_context = self.uow.orders.get_by_item_id(item_id)
        if not item_context:
            raise NotFoundError("Item de pedido não encontrado")

        order, _ = item_context
        self._ensure_owner_or_admin(order, current_user, "adicionar itens a este pedido")

        result = self.uow.orders.remove_item(item_id)
        if not result:
            raise NotFoundError("Item de pedido não encontrado")

        order, removed_item = result
        self.uow.commit()
        return order, removed_item

    def cancel_order(self, order_id: int, current_user: User) -> Order | None:
        order = self._get_order_or_raise(order_id)
        self._ensure_owner_or_admin(order, current_user, "cancelar este pedido")
        if order.status == OrderStatus.CANCELED.value:
            return None
        updated_order = self.uow.orders.set_status(order_id, OrderStatus.CANCELED.value)
        self.uow.commit()
        return updated_order

    def finish_order(self, order_id: int, current_user: User) -> Order | None:
        order = self._get_order_or_raise(order_id)
        self._ensure_owner_or_admin(order, current_user, "cancelar este pedido")
        if order.status == OrderStatus.FINISHED.value:
            return None
        updated_order = self.uow.orders.set_status(order_id, OrderStatus.FINISHED.value)
        self.uow.commit()
        return updated_order

    def _get_order_or_raise(self, order_id: int) -> Order:
        order = self.uow.orders.get_by_id(order_id)
        if not order:
            raise NotFoundError("Pedido não encontrado")
        return order

    def _ensure_owner_or_admin(
        self,
        order: Order,
        current_user: User,
        action: str,
    ) -> None:
        if not current_user.admin and current_user.id != order.usuario:
            raise UnauthorizedError(f"Você não tem permissão para {action}")
