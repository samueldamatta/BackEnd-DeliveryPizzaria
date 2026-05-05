from __future__ import annotations

from typing import Protocol

from app.domain.entities import Order, OrderItem, User


class UserRepository(Protocol):
    def get_by_id(self, user_id: int) -> User | None:
        ...

    def get_by_email(self, email: str) -> User | None:
        ...

    def create(self, user: User) -> User:
        ...


class OrderRepository(Protocol):
    def create(self, user_id: int) -> Order:
        ...

    def get_by_id(self, order_id: int) -> Order | None:
        ...

    def list_all(self) -> list[Order]:
        ...

    def list_by_user(self, user_id: int) -> list[Order]:
        ...

    def add_item(self, order_id: int, item: OrderItem) -> tuple[Order, OrderItem]:
        ...

    def get_by_item_id(self, item_id: int) -> tuple[Order, OrderItem] | None:
        ...

    def remove_item(self, item_id: int) -> tuple[Order, OrderItem] | None:
        ...

    def set_status(self, order_id: int, status: str) -> Order | None:
        ...


class UnitOfWork(Protocol):
    users: UserRepository
    orders: OrderRepository

    def commit(self) -> None:
        ...

    def rollback(self) -> None:
        ...
