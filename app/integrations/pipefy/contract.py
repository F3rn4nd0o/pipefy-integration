from dataclasses import dataclass


@dataclass(frozen=True)
class PipefyFieldContract:
    cliente_email: str
    status: str
    tipo_solicitacao: str
    valor_patrimonio: str
    prioridade: str


@dataclass(frozen=True)
class PipefyCardContract:
    pipe_id: int
    fields: PipefyFieldContract


PIPEFY_CARD_CONTRACT = PipefyCardContract(
    pipe_id=123456,
    fields=PipefyFieldContract(
        cliente_email="cliente_email",
        status="status",
        tipo_solicitacao="tipo_solicitacao",
        valor_patrimonio="valor_patrimonio",
        prioridade="prioridade",
    ),
)
