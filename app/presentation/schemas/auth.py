from typing import Optional

from pydantic import BaseModel, ConfigDict


class UsuarioSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    nome: str
    email: str
    senha: str
    telefone: str
    ativo: Optional[bool]
    admin: Optional[bool]


class LoginSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: str
    senha: str
