from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "PENDENTE"
    CANCELED = "CANCELADO"
    FINISHED = "FINALIZADO"


@dataclass
class User:
    id: int | None
    nome: str
    email: str
    senha: str
    telefone: str | None = None
    ativo: bool = True
    admin: bool = False


@dataclass
class OrderItem:
    quantidade: int
    sabor: str
    tamanho: str
    preco_unitario: float
    id: int | None = None
    pedido: int | None = None


@dataclass
class Order:
    usuario: int
    id: int | None = None
    status: str = OrderStatus.PENDING.value
    preco: float = 0
    itens: list[OrderItem] = field(default_factory=list)

    def recalculate_total(self) -> None:
        self.preco = sum(item.preco_unitario * item.quantidade for item in self.itens)
