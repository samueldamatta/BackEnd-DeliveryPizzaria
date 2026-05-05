from typing import List

from fastapi import APIRouter, Depends

from app.application.order_use_cases import (
    AddOrderItemInput,
    CreateOrderInput,
    OrderUseCases,
)
from app.domain.entities import User
from app.presentation.api.dependencies import get_order_use_cases, verificar_token
from app.presentation.schemas import (
    ItemPedidoSchema,
    PedidoSchema,
    ResponsePedidoSchema,
)


order_router = APIRouter(
    prefix="/pedidos",
    tags=["pedidos"],
)


@order_router.post("/")
async def criar_pedido(
    pedido_schema: PedidoSchema,
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    novo_pedido = use_cases.create_order(CreateOrderInput(usuario=pedido_schema.usuario))
    return {"mensagem": f"Pedido criado com sucesso. ID do pedido: {novo_pedido.id}"}


@order_router.patch("/cancelar/{id_pedido}")
async def cancelar_pedido(
    id_pedido: int,
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    pedido = use_cases.cancel_order(id_pedido, usuario)
    if pedido is None:
        return {"mensagem": "Pedido já está cancelado"}
    return {
        "mensagem": f"Pedido {id_pedido} cancelado com sucesso",
        "pedido": pedido,
    }


@order_router.get("/")
async def listar_pedidos(
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    pedidos = use_cases.list_all_orders(usuario)
    return {"pedidos": pedidos}


@order_router.patch("/adicionar_item/{id_pedido}")
async def adicionar_item_pedido(
    id_pedido: int,
    item_pedido_schema: ItemPedidoSchema,
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    pedido, item_pedido = use_cases.add_item(
        id_pedido,
        AddOrderItemInput(
            quantidade=item_pedido_schema.quantidade,
            sabor=item_pedido_schema.sabor,
            tamanho=item_pedido_schema.tamanho,
            preco_unitario=item_pedido_schema.preco_unitario,
        ),
        usuario,
    )
    return {
        "mensagem": f"Item adicionado ao pedido {id_pedido} com sucesso",
        "item_pedido": item_pedido.id,
        "preco_total_pedido": pedido.preco,
    }


@order_router.delete("/{id_item_pedido}")
async def remover_item_pedido(
    id_item_pedido: int,
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    pedido, _ = use_cases.remove_item(id_item_pedido, usuario)
    return {
        "preco_total_pedido": pedido.preco,
        "itens_pedido": pedido.itens,
        "mensagem": f"Item de pedido {pedido} removido com sucesso",
    }


@order_router.patch("/finalizar/{id_pedido}")
async def finalizar_pedido(
    id_pedido: int,
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    pedido = use_cases.finish_order(id_pedido, usuario)
    if pedido is None:
        return {"mensagem": "Pedido já está finalizado"}
    return {
        "mensagem": f"Pedido {pedido.id} finalizado com sucesso",
        "pedido": pedido,
    }


@order_router.get("/({id_pedido})")
async def vizualizar_pedido(
    id_pedido: int,
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    pedido = use_cases.get_order_details(id_pedido, usuario)
    return {
        "quantidade_itens": len(pedido.itens),
        "pedido": pedido,
    }


@order_router.get("/listar/pedidos_usuario", response_model=List[ResponsePedidoSchema])
async def listar_pedidos_usuario(
    usuario: User = Depends(verificar_token),
    use_cases: OrderUseCases = Depends(get_order_use_cases),
):
    return use_cases.list_user_orders(usuario)
