from sqlalchemy.orm import Session

from app.infrastructure.repositories.sqlalchemy_orders import SQLAlchemyOrderRepository
from app.infrastructure.repositories.sqlalchemy_users import SQLAlchemyUserRepository


class SQLAlchemyUnitOfWork:
    def __init__(self, session: Session):
        self.session = session
        self.users = SQLAlchemyUserRepository(session)
        self.orders = SQLAlchemyOrderRepository(session)

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()
