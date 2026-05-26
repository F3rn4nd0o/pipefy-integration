from sqlalchemy.orm import Session

from app.integrations.pipefy.client import PipefyClient
from app.repositories.sqlalchemy.cliente_repository import SqlAlchemyClienteRepository
from app.repositories.sqlalchemy.webhook_event_repository import SqlAlchemyWebhookEventRepository
from app.use_cases.create_cliente import CreateClienteUseCase
from app.use_cases.process_pipefy_webhook import ProcessPipefyWebhookUseCase


def create_cliente_use_case(db: Session) -> CreateClienteUseCase:
    return CreateClienteUseCase(
        session=db,
        cliente_repository=SqlAlchemyClienteRepository(session=db),
        pipefy_client=PipefyClient(),
    )


def process_pipefy_webhook_use_case(db: Session) -> ProcessPipefyWebhookUseCase:
    return ProcessPipefyWebhookUseCase(
        session=db,
        cliente_repository=SqlAlchemyClienteRepository(session=db),
        webhook_event_repository=SqlAlchemyWebhookEventRepository(session=db),
        pipefy_client=PipefyClient(),
    )
