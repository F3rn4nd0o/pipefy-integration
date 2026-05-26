from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import create_cliente_use_case
from app.api.schemas.clientes import ClienteCreateRequest, ClienteResponse
from app.core.db import get_db_session
from app.use_cases.create_cliente import CreateClienteUseCase

router = APIRouter(prefix="/clientes", tags=["clientes"])


@router.post("", response_model=ClienteResponse, status_code=status.HTTP_201_CREATED)
def create_cliente(
    payload: ClienteCreateRequest,
    db: Session = Depends(get_db_session),
) -> ClienteResponse:
    use_case: CreateClienteUseCase = create_cliente_use_case(db)
    cliente, _pipefy_payload = use_case.execute(
        cliente_nome=payload.cliente_nome,
        cliente_email=payload.cliente_email,
        tipo_solicitacao=payload.tipo_solicitacao,
        valor_patrimonio=payload.valor_patrimonio,
    )
    return ClienteResponse.model_validate(cliente)
