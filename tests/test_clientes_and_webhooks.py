from datetime import datetime, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cliente import Cliente
from app.models.webhook_event import WebhookEvent

def criar_cliente(client_payload: dict, client) -> None:
    response = client.post("/clientes", json=client_payload)
    assert response.status_code == 201


def test_cria_cliente_payload_valido_e_persiste(client, db_session: Session) -> None:
    payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000,
    }
    response = client.post("/clientes", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["cliente_email"] == payload["cliente_email"]
    assert data["status"] == "Aguardando Análise"

    cliente = db_session.scalar(select(Cliente).where(Cliente.cliente_email == payload["cliente_email"]))
    assert cliente is not None
    assert cliente.status == "Aguardando Análise"


def test_cria_cliente_com_email_duplicado_retorna_409(client) -> None:
    payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000,
    }
    first = client.post("/clientes", json=payload)
    second = client.post("/clientes", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["code"] == "duplicate_cliente_email"
    assert second.json()["details"]["cliente_email"] == payload["cliente_email"]


def test_cria_cliente_com_payload_invalido_retorna_422(client) -> None:
    payload = {
        "cliente_nome": "",
        "cliente_email": "email-invalido",
        "tipo_solicitacao": "",
        "valor_patrimonio": 0,
    }
    response = client.post("/clientes", json=payload)

    assert response.status_code == 422
    data = response.json()
    assert data["code"] == "invalid_payload"
    assert data["message"] == "Payload inválido."
    assert data["details"]["errors"]


def test_webhook_define_prioridade_alta_e_processa(client, db_session: Session) -> None:
    criar_cliente(
        {
            "cliente_nome": "João Silva",
            "cliente_email": "joao.silva@example.com",
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": 250000,
        },
        client,
    )
    payload = {
        "event_id": "evt_alta",
        "card_id": "card_1",
        "cliente_email": "joao.silva@example.com",
        "timestamp": "2026-05-18T12:00:00Z",
    }
    response = client.post("/webhooks/pipefy/card-updated", json=payload)
    assert response.status_code == 200
    assert response.json()["prioridade"] == "prioridade_alta"

    cliente = db_session.scalar(select(Cliente).where(Cliente.cliente_email == payload["cliente_email"]))
    evento = db_session.scalar(select(WebhookEvent).where(WebhookEvent.event_id == payload["event_id"]))
    assert cliente is not None
    assert cliente.status == "Processado"
    assert cliente.prioridade == "prioridade_alta"
    assert evento is not None


def test_webhook_define_prioridade_normal_e_processa(client, db_session: Session) -> None:
    criar_cliente(
        {
            "cliente_nome": "Maria Souza",
            "cliente_email": "maria.souza@example.com",
            "tipo_solicitacao": "Nova aplicação",
            "valor_patrimonio": 199999,
        },
        client,
    )
    payload = {
        "event_id": "evt_normal",
        "card_id": "card_2",
        "cliente_email": "maria.souza@example.com",
        "timestamp": "2026-05-18T12:00:00Z",
    }
    response = client.post("/webhooks/pipefy/card-updated", json=payload)
    assert response.status_code == 200
    assert response.json()["prioridade"] == "prioridade_normal"

    cliente = db_session.scalar(select(Cliente).where(Cliente.cliente_email == payload["cliente_email"]))
    assert cliente is not None
    assert cliente.status == "Processado"
    assert cliente.prioridade == "prioridade_normal"


def test_webhook_bloqueia_evento_duplicado_com_409_e_mantem_estado(client, db_session: Session) -> None:
    criar_cliente(
        {
            "cliente_nome": "Carlos Lima",
            "cliente_email": "carlos.lima@example.com",
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": 250000,
        },
        client,
    )

    payload = {
        "event_id": "evt_duplicate",
        "card_id": "card_3",
        "cliente_email": "carlos.lima@example.com",
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
    }
    first = client.post("/webhooks/pipefy/card-updated", json=payload)
    cliente_before_duplicate = db_session.scalar(
        select(Cliente).where(Cliente.cliente_email == "carlos.lima@example.com")
    )
    event_count_before_duplicate = len(db_session.scalars(select(WebhookEvent)).all())
    second = client.post("/webhooks/pipefy/card-updated", json=payload)

    assert first.status_code == 200
    assert second.status_code == 409
    assert second.json()["code"] == "duplicate_event"

    cliente_after_duplicate = db_session.scalar(
        select(Cliente).where(Cliente.cliente_email == "carlos.lima@example.com")
    )
    event_count_after_duplicate = len(db_session.scalars(select(WebhookEvent)).all())

    assert cliente_before_duplicate is not None
    assert cliente_after_duplicate is not None
    assert cliente_after_duplicate.status == cliente_before_duplicate.status
    assert cliente_after_duplicate.prioridade == cliente_before_duplicate.prioridade
    assert event_count_before_duplicate == 1
    assert event_count_after_duplicate == event_count_before_duplicate


def test_estado_final_no_banco_apos_webhook(client, db_session: Session) -> None:
    criar_cliente(
        {
            "cliente_nome": "Ana Costa",
            "cliente_email": "ana.costa@example.com",
            "tipo_solicitacao": "Nova aplicação",
            "valor_patrimonio": 350000,
        },
        client,
    )

    response = client.post(
        "/webhooks/pipefy/card-updated",
        json={
            "event_id": "evt_final_state",
            "card_id": "card_4",
            "cliente_email": "ana.costa@example.com",
            "timestamp": "2026-05-18T12:00:00Z",
        },
    )
    assert response.status_code == 200

    cliente = db_session.scalar(select(Cliente).where(Cliente.cliente_email == "ana.costa@example.com"))
    evento = db_session.scalar(select(WebhookEvent).where(WebhookEvent.event_id == "evt_final_state"))
    assert cliente is not None
    assert cliente.status == "Processado"
    assert cliente.prioridade == "prioridade_alta"
    assert evento is not None
    assert evento.card_id == "card_4"
