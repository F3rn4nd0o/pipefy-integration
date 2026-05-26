from abc import ABC, abstractmethod

from app.models.cliente import Cliente


class ClienteRepository(ABC):
    @abstractmethod
    def create(self, *, cliente: Cliente) -> Cliente:
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, *, cliente_email: str) -> Cliente | None:
        raise NotImplementedError

    @abstractmethod
    def update(self, *, cliente: Cliente) -> Cliente:
        raise NotImplementedError
