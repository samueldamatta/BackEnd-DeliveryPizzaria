from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import pegar_sessao, verificar_token
from schemas import PedidoSchema, ItemPedidoSchema, ResponsePedidoSchema
from models import Pedido, Usuario, ItensPedidos
from typing import List


order_router = APIRouter(prefix="/pedidos", tags=["pedidos"], dependencies=[Depends(verificar_token)])

@order_router.post("/")
async def criar_pedido(pedido_schema: PedidoSchema, session: Session = Depends(pegar_sessao)):
    novo_pedido = Pedido(usuario=pedido_schema.usuario)
    session.add(novo_pedido)
    session.commit()
    return {"mensagem": f"Pedido criado com sucesso. ID do pedido: {novo_pedido.id}"}

@order_router.patch("/cancelar/{id_pedido}")
async def cancelar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    #Admin ou o próprio usuário pode cancelar o pedido
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para cancelar este pedido")
    if pedido.status == "CANCELADO":
        return {"mensagem": "Pedido já está cancelado"}
    pedido.status = "CANCELADO"
    session.commit()
    return {"mensagem": f"Pedido {id_pedido} cancelado com sucesso",
            "pedido": pedido
        }

@order_router.get("/")
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    if usuario.admin == False:
        raise HTTPException(status_code=401, detail="Apenas administradores podem listar todos os pedidos")
    else:
        pedidos = session.query(Pedido).all()
        return {"pedidos": pedidos}

@order_router.patch("/adicionar_item/{id_pedido}")
async def adicionar_item_pedido(id_pedido: int, item_pedido_schema: ItemPedidoSchema, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    elif not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para adicionar itens a este pedido")
    item_pedido = ItensPedidos(item_pedido_schema.quantidade, item_pedido_schema.sabor, item_pedido_schema.tamanho, item_pedido_schema.preco_unitario, id_pedido)
    session.add(item_pedido)
    pedido.calcular_preco_total()
    session.commit()
    return {"mensagem": f"Item adicionado ao pedido {id_pedido} com sucesso",
            "item_pedido": item_pedido.id,
            "preco_total_pedido": pedido.preco
        }

@order_router.delete("/{id_item_pedido}")
async def remover_item_pedido(id_item_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    item_pedido = session.query(ItensPedidos).filter(ItensPedidos.id == id_item_pedido).first()
    pedido = session.query(Pedido).filter(Pedido.id == item_pedido.pedido).first()
    if not item_pedido:
        raise HTTPException(status_code=404, detail="Item de pedido não encontrado")
    elif not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para adicionar itens a este pedido")
    session.delete(item_pedido)
    pedido.calcular_preco_total()
    session.commit()
    return {       
        "preco_total_pedido": pedido.preco,
        "itens_pedido" : pedido.itens,
        "mensagem": f"Item de pedido {pedido} removido com sucesso" 
        }

@order_router.patch("/finalizar/{id_pedido}")
async def finalizar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    #Admin ou o próprio usuário pode cancelar o pedido
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para cancelar este pedido")
    if pedido.status == "FINALIZADO":
        return {"mensagem": "Pedido já está finalizado"}
    pedido.status = "FINALIZADO"
    session.commit()
    return {"mensagem": f"Pedido {pedido.id} finalizado com sucesso",
            "pedido": pedido
        }

@order_router.get("/({id_pedido})")
async def vizualizar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para ver este pedido")
    return {
            "quantidade_itens": len(pedido.itens),
            "pedido": pedido
        }

@order_router.get("/listar/pedidos_usuario", response_model=List[ResponsePedidoSchema])
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
        pedidos = session.query(Pedido).filter(Pedido.usuario == usuario.id).all()
        return pedidos



