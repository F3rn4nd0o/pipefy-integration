from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import DuplicatedClienteEmailError
from app.integrations.pipefy.client import PipefyClient, PipefyPayload
from app.models.cliente import Cliente
from app.repositories.interfaces.cliente_repository import ClienteRepository


class CreateClienteUseCase:
    def __init__(self, session: Session, cliente_repository: ClienteRepository, pipefy_client: PipefyClient):
        self.session = session
        self.cliente_repository = cliente_repository
        self.pipefy_client = pipefy_client

    def execute(
        self,
        *,
        cliente_nome: str,
        cliente_email: str,
        tipo_solicitacao: str,
        valor_patrimonio: Decimal,
    ) -> tuple[Cliente, PipefyPayload]:
        if self.cliente_repository.find_by_email(cliente_email=cliente_email) is not None:
            raise DuplicatedClienteEmailError(cliente_email=cliente_email)

        cliente = Cliente(
            cliente_nome=cliente_nome,
            cliente_email=cliente_email,
            tipo_solicitacao=tipo_solicitacao,
            valor_patrimonio=valor_patrimonio,
            status="Aguardando Análise",
        )
        persisted = self.cliente_repository.create(cliente=cliente)

        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            if self.cliente_repository.find_by_email(cliente_email=cliente_email) is not None:
                raise DuplicatedClienteEmailError(cliente_email=cliente_email) from exc
            raise

        self.session.refresh(persisted)
        payload = self.pipefy_client.build_create_card_payload(cliente=persisted)
        return persisted, payload
