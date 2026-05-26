from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field


class ClienteCreateRequest(BaseModel):
    cliente_nome: str = Field(min_length=1)
    cliente_email: EmailStr
    tipo_solicitacao: str = Field(min_length=1)
    valor_patrimonio: Decimal = Field(gt=0)


class ClienteResponse(BaseModel):
    id: int
    cliente_nome: str
    cliente_email: EmailStr
    tipo_solicitacao: str
    valor_patrimonio: Decimal
    status: str
    prioridade: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
