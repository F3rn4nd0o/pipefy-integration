from decimal import Decimal

from app.integrations.pipefy.client import PipefyClient
from app.models.cliente import Cliente

EXPECTED_CREATE_CARD_MUTATION = """
mutation CreateCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
  }
}
""".strip()

EXPECTED_UPDATE_CARD_FIELD_MUTATION = """
mutation UpdateCardField($input: UpdateCardFieldInput!) {
  updateCardField(input: $input) {
    card {
      id
      title
    }
  }
}
""".strip()


def test_build_create_card_payload_usa_mutation_documentada() -> None:
    pipefy_client = PipefyClient()
    cliente = Cliente(
        cliente_nome="João Silva",
        cliente_email="joao.silva@example.com",
        tipo_solicitacao="Atualização cadastral",
        valor_patrimonio=Decimal("250000"),
        status="Aguardando Análise",
    )

    payload = pipefy_client.build_create_card_payload(cliente=cliente)

    assert payload.query == EXPECTED_CREATE_CARD_MUTATION
    assert payload.variables == {
        "input": {
            "pipe_id": 123456,
            "title": "João Silva - Atualização cadastral",
            "fields_attributes": [
                {"field_id": "cliente_email", "field_value": "joao.silva@example.com"},
                {"field_id": "status", "field_value": "Aguardando Análise"},
                {"field_id": "tipo_solicitacao", "field_value": "Atualização cadastral"},
                {"field_id": "valor_patrimonio", "field_value": "250000"},
            ],
        }
    }


def test_build_update_card_field_payload_usa_mutation_documentada() -> None:
    pipefy_client = PipefyClient()

    payload = pipefy_client.build_update_card_field_payload(
        card_id="card_123",
        field_id="status",
        new_value="Processado",
    )

    assert payload.query == EXPECTED_UPDATE_CARD_FIELD_MUTATION
    assert payload.variables == {
        "input": {
            "card_id": "card_123",
            "field_id": "status",
            "new_value": "Processado",
        }
    }
