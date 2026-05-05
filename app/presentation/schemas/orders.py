from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class ItemPedidoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    quantidade: int
    sabor: str
    tamanho: str
    preco_unitario: float


class PedidoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    usuario: int
    itens: Optional[List[ItemPedidoSchema]] = []


class ResponsePedidoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    preco: float
    itens: List[ItemPedidoSchema]
