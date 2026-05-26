from datetime import datetime, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.errors import DuplicatedWebhookEventError
from app.integrations.pipefy.client import PipefyClient
from app.models.cliente import Cliente
from app.models.webhook_event import WebhookEvent
from app.use_cases.process_pipefy_webhook import ProcessPipefyWebhookUseCase


class FakeSession:
    def __init__(self) -> None:
        self.rollback_called = False

    def commit(self) -> None:
        raise IntegrityError("erro de concorrência", params={}, orig=Exception("detalhe qualquer"))

    def rollback(self) -> None:
        self.rollback_called = True


class FakeClienteRepository:
    def __init__(self, cliente: Cliente) -> None:
        self.cliente = cliente

    def create(self, *, cliente: Cliente) -> Cliente:
        return cliente

    def find_by_email(self, *, cliente_email: str) -> Cliente | None:
        if self.cliente.cliente_email == cliente_email:
            return self.cliente
        return None

    def update(self, *, cliente: Cliente) -> Cliente:
        self.cliente = cliente
        return cliente


class FakeWebhookEventRepository:
    def __init__(self, exists_answers: list[bool]) -> None:
        self.exists_answers = exists_answers
        self.exists_calls = 0
        self.created_events: list[WebhookEvent] = []

    def exists(self, *, event_id: str) -> bool:
        answer = self.exists_answers[min(self.exists_calls, len(self.exists_answers) - 1)]
        self.exists_calls += 1
        return answer

    def create(self, *, webhook_event: WebhookEvent) -> WebhookEvent:
        self.created_events.append(webhook_event)
        return webhook_event


def _build_cliente() -> Cliente:
    return Cliente(
        cliente_nome="Cliente Teste",
        cliente_email="cliente.teste@example.com",
        tipo_solicitacao="Atualização cadastral",
        valor_patrimonio=Decimal("250000"),
        status="Aguardando Análise",
    )


def test_concorrencia_de_evento_duplicado_retorna_erro_de_dominio_sem_match_de_string() -> None:
    session = FakeSession()
    cliente_repo = FakeClienteRepository(cliente=_build_cliente())
    webhook_repo = FakeWebhookEventRepository(exists_answers=[False, True])
    use_case = ProcessPipefyWebhookUseCase(
        session=session,
        cliente_repository=cliente_repo,
        webhook_event_repository=webhook_repo,
        pipefy_client=PipefyClient(),
    )

    with pytest.raises(DuplicatedWebhookEventError):
        use_case.execute(
            event_id="evt_race",
            card_id="card_1",
            cliente_email="cliente.teste@example.com",
            timestamp=datetime.now(tz=timezone.utc),
        )

    assert session.rollback_called is True


def test_integrity_error_nao_duplicado_e_propagado() -> None:
    session = FakeSession()
    cliente_repo = FakeClienteRepository(cliente=_build_cliente())
    webhook_repo = FakeWebhookEventRepository(exists_answers=[False, False])
    use_case = ProcessPipefyWebhookUseCase(
        session=session,
        cliente_repository=cliente_repo,
        webhook_event_repository=webhook_repo,
        pipefy_client=PipefyClient(),
    )

    with pytest.raises(IntegrityError):
        use_case.execute(
            event_id="evt_not_duplicate",
            card_id="card_2",
            cliente_email="cliente.teste@example.com",
            timestamp=datetime.now(tz=timezone.utc),
        )

    assert session.rollback_called is True
