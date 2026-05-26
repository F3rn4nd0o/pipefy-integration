from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cliente import Cliente
from app.repositories.interfaces.cliente_repository import ClienteRepository


class SqlAlchemyClienteRepository(ClienteRepository):
    def __init__(self, session: Session):
        self.session = session

    def create(self, *, cliente: Cliente) -> Cliente:
        self.session.add(cliente)
        self.session.flush()
        self.session.refresh(cliente)
        return cliente

    def find_by_email(self, *, cliente_email: str) -> Cliente | None:
        query = select(Cliente).where(Cliente.cliente_email == cliente_email)
        return self.session.scalar(query)

    def update(self, *, cliente: Cliente) -> Cliente:
        self.session.add(cliente)
        self.session.flush()
        self.session.refresh(cliente)
        return cliente
