from __future__ import annotations

from sqlalchemy.orm import Session

from app.domain.entities import User
from app.infrastructure.database.models import UserModel
from app.infrastructure.repositories.mappers import user_to_domain


class SQLAlchemyUserRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        model = self.session.query(UserModel).filter(UserModel.id == user_id).first()
        return user_to_domain(model) if model else None

    def get_by_email(self, email: str) -> User | None:
        model = self.session.query(UserModel).filter(UserModel.email == email).first()
        return user_to_domain(model) if model else None

    def create(self, user: User) -> User:
        model = UserModel(
            nome=user.nome,
            email=user.email,
            senha=user.senha,
            telefone=user.telefone,
            ativo=user.ativo,
            admin=user.admin,
        )
        self.session.add(model)
        self.session.flush()
        return user_to_domain(model)
