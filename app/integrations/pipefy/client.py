from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.integrations.pipefy.contract import PIPEFY_CARD_CONTRACT
from app.models.cliente import Cliente


CREATE_CARD_MUTATION = """
mutation CreateCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
  }
}
""".strip()

UPDATE_CARD_FIELD_MUTATION = """
mutation UpdateCardField($input: UpdateCardFieldInput!) {
  updateCardField(input: $input) {
    card {
      id
      title
    }
  }
}
""".strip()


@dataclass
class PipefyPayload:
    query: str
    variables: dict[str, Any]


class PipefyClient:
    def build_create_card_payload(self, *, cliente: Cliente) -> PipefyPayload:
        variables = {
            "input": {
                "pipe_id": PIPEFY_CARD_CONTRACT.pipe_id,
                "title": f"{cliente.cliente_nome} - {cliente.tipo_solicitacao}",
                "fields_attributes": [
                    {"field_id": PIPEFY_CARD_CONTRACT.fields.cliente_email, "field_value": cliente.cliente_email},
                    {"field_id": PIPEFY_CARD_CONTRACT.fields.status, "field_value": cliente.status},
                    {
                        "field_id": PIPEFY_CARD_CONTRACT.fields.tipo_solicitacao,
                        "field_value": cliente.tipo_solicitacao,
                    },
                    {
                        "field_id": PIPEFY_CARD_CONTRACT.fields.valor_patrimonio,
                        "field_value": str(Decimal(cliente.valor_patrimonio)),
                    },
                ],
            }
        }
        return PipefyPayload(query=CREATE_CARD_MUTATION, variables=variables)

    def build_update_card_field_payload(
        self,
        *,
        card_id: str,
        field_id: str,
        new_value: str,
    ) -> PipefyPayload:
        variables = {
            "input": {
                "card_id": card_id,
                "field_id": field_id,
                "new_value": new_value,
            }
        }
        return PipefyPayload(query=UPDATE_CARD_FIELD_MUTATION, variables=variables)
