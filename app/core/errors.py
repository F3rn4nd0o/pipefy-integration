from dataclasses import dataclass, field
from typing import Any


@dataclass
class AppError(Exception):
    code: str
    message: str
    status_code: int
    details: dict[str, Any] = field(default_factory=dict)


class DuplicatedWebhookEventError(AppError):
    def __init__(self, event_id: str):
        super().__init__(
            code="duplicate_event",
            message="Evento já processado.",
            status_code=409,
            details={"event_id": event_id},
        )


class ClienteNotFoundError(AppError):
    def __init__(self, cliente_email: str):
        super().__init__(
            code="cliente_not_found",
            message="Cliente não encontrado.",
            status_code=404,
            details={"cliente_email": cliente_email},
        )


class DuplicatedClienteEmailError(AppError):
    def __init__(self, cliente_email: str):
        super().__init__(
            code="duplicate_cliente_email",
            message="Já existe cliente com este e-mail.",
            status_code=409,
            details={"cliente_email": cliente_email},
        )
