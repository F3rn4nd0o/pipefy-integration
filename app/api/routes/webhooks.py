from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import process_pipefy_webhook_use_case
from app.api.schemas.webhooks import PipefyWebhookCardUpdatedRequest, PipefyWebhookCardUpdatedResponse
from app.core.db import get_db_session
from app.use_cases.process_pipefy_webhook import ProcessPipefyWebhookUseCase

router = APIRouter(prefix="/webhooks/pipefy", tags=["webhooks"])


@router.post(
    "/card-updated",
    response_model=PipefyWebhookCardUpdatedResponse,
    status_code=status.HTTP_200_OK,
)
def process_card_updated_webhook(
    payload: PipefyWebhookCardUpdatedRequest,
    db: Session = Depends(get_db_session),
) -> PipefyWebhookCardUpdatedResponse:
    use_case: ProcessPipefyWebhookUseCase = process_pipefy_webhook_use_case(db)
    prioridade, _pipefy_payloads = use_case.execute(
        event_id=payload.event_id,
        card_id=payload.card_id,
        cliente_email=payload.cliente_email,
        timestamp=payload.timestamp,
    )
    return PipefyWebhookCardUpdatedResponse(
        event_id=payload.event_id,
        status="Processado",
        prioridade=prioridade,
    )
