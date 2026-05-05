from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

from app.core.config import settings
from app.core.security import JwtService, PasswordHasher
from app.domain.entities import User
from app.domain.exceptions import AuthenticationError, ConflictError
from app.domain.repositories import UnitOfWork


@dataclass
class CreateAccountInput:
    nome: str
    email: str
    senha: str
    telefone: str | None
    ativo: bool | None
    admin: bool | None


class AuthUseCases:
    def __init__(
        self,
        uow: UnitOfWork,
        password_hasher: PasswordHasher,
        jwt_service: JwtService,
    ):
        self.uow = uow
        self.password_hasher = password_hasher
        self.jwt_service = jwt_service

    def create_account(self, data: CreateAccountInput) -> User:
        if self.uow.users.get_by_email(data.email):
            raise ConflictError("E-mail do usuário já cadastrado")

        user = User(
            id=None,
            nome=data.nome,
            email=data.email,
            senha=self.password_hasher.hash(data.senha),
            telefone=data.telefone,
            ativo=True if data.ativo is None else data.ativo,
            admin=False if data.admin is None else data.admin,
        )
        created_user = self.uow.users.create(user)
        self.uow.commit()
        return created_user

    def authenticate_user(self, email: str, senha: str) -> User:
        user = self.uow.users.get_by_email(email)
        if not user or not self.password_hasher.verify(senha, user.senha):
            raise AuthenticationError("E-mail ou senha inválidos")
        return user

    def login(self, email: str, senha: str) -> dict[str, str]:
        user = self.authenticate_user(email, senha)
        return {
            "access_token": self.jwt_service.create_token(user.id),
            "refresh_token": self.jwt_service.create_token(
                user.id,
                duration=timedelta(days=7),
            ),
            "token_type": "Bearer",
        }

    def login_form(self, email: str, senha: str) -> dict[str, str]:
        user = self.authenticate_user(email, senha)
        return {
            "access_token": self.jwt_service.create_token(user.id),
            "token_type": "Bearer",
        }

    def refresh_access_token(self, user: User) -> dict[str, str]:
        return {
            "access_token": self.jwt_service.create_token(
                user.id,
                duration=timedelta(minutes=settings.access_token_expire_minutes),
            ),
            "token_type": "Bearer",
        }
