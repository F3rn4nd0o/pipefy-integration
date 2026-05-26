from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ClienteNotFoundError, DuplicatedWebhookEventError
from app.integrations.pipefy.contract import PIPEFY_CARD_CONTRACT
from app.integrations.pipefy.client import PipefyClient, PipefyPayload
from app.models.webhook_event import WebhookEvent
from app.repositories.interfaces.cliente_repository import ClienteRepository
from app.repositories.interfaces.webhook_event_repository import WebhookEventRepository


class ProcessPipefyWebhookUseCase:
    def __init__(
        self,
        session: Session,
        cliente_repository: ClienteRepository,
        webhook_event_repository: WebhookEventRepository,
        pipefy_client: PipefyClient,
    ):
        self.session = session
        self.cliente_repository = cliente_repository
        self.webhook_event_repository = webhook_event_repository
        self.pipefy_client = pipefy_client

    def execute(
        self,
        *,
        event_id: str,
        card_id: str,
        cliente_email: str,
        timestamp: datetime,
    ) -> tuple[str, list[PipefyPayload]]:
        if self.webhook_event_repository.exists(event_id=event_id):
            raise DuplicatedWebhookEventError(event_id=event_id)

        cliente = self.cliente_repository.find_by_email(cliente_email=cliente_email)
        if cliente is None:
            raise ClienteNotFoundError(cliente_email=cliente_email)

        prioridade = "prioridade_alta" if float(cliente.valor_patrimonio) >= 200000 else "prioridade_normal"
        cliente.status = "Processado"
        cliente.prioridade = prioridade

        payloads = [
            self.pipefy_client.build_update_card_field_payload(
                card_id=card_id,
                field_id=PIPEFY_CARD_CONTRACT.fields.status,
                new_value="Processado",
            ),
            self.pipefy_client.build_update_card_field_payload(
                card_id=card_id,
                field_id=PIPEFY_CARD_CONTRACT.fields.prioridade,
                new_value=prioridade,
            ),
        ]

        self.cliente_repository.update(cliente=cliente)
        self.webhook_event_repository.create(
            webhook_event=WebhookEvent(
                event_id=event_id,
                card_id=card_id,
                cliente_email=cliente_email,
                received_at=timestamp,
            )
        )

        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            # Revalida pelo estado persistido para não depender de texto de erro do driver.
            if self.webhook_event_repository.exists(event_id=event_id):
                raise DuplicatedWebhookEventError(event_id=event_id) from exc
            raise

        return prioridade, payloads
