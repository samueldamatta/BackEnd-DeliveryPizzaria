from collections.abc import Generator

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.application.auth_use_cases import AuthUseCases
from app.application.order_use_cases import OrderUseCases
from app.core.security import jwt_service, password_hasher
from app.domain.entities import User
from app.infrastructure.database.session import get_session
from app.infrastructure.repositories.unit_of_work import SQLAlchemyUnitOfWork


oauth2_schema = OAuth2PasswordBearer(tokenUrl="auth/login-form")


def pegar_sessao() -> Generator[Session, None, None]:
    session = get_session()
    try:
        yield session
    finally:
        session.close()


def get_uow(session: Session = Depends(pegar_sessao)) -> SQLAlchemyUnitOfWork:
    return SQLAlchemyUnitOfWork(session)


def get_auth_use_cases(
    uow: SQLAlchemyUnitOfWork = Depends(get_uow),
) -> AuthUseCases:
    return AuthUseCases(uow, password_hasher, jwt_service)


def get_order_use_cases(
    uow: SQLAlchemyUnitOfWork = Depends(get_uow),
) -> OrderUseCases:
    return OrderUseCases(uow)


def verificar_token(
    token: str = Depends(oauth2_schema),
    uow: SQLAlchemyUnitOfWork = Depends(get_uow),
) -> User:
    try:
        user_id = jwt_service.decode_user_id(token)
    except (JWTError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")

    user = uow.users.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return user
