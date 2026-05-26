from datetime import datetime

from pydantic import BaseModel, EmailStr


class PipefyWebhookCardUpdatedRequest(BaseModel):
    event_id: str
    card_id: str
    cliente_email: EmailStr
    timestamp: datetime


class PipefyWebhookCardUpdatedResponse(BaseModel):
    event_id: str
    status: str
    prioridade: str
