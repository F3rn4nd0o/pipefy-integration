# PefyTeste - FastAPI + PostgreSQL + Pipefy Webhook

Implementação backend end-to-end em Python/FastAPI com arquitetura por camadas, PostgreSQL em Docker Compose, Alembic e testes automatizados com Pytest.

## 1) Pré-requisitos

- Python 3.11+
- Docker + Docker Compose
- (Opcional) `virtualenv`
- (Opcional) `make`

## 2) Fluxo único (setup + migrate + testes)

Comando único recomendado:

```bash
python scripts/run_all.py
```

Alternativa com `Makefile`:

```bash
make all
```

## 3) Subir PostgreSQL via Docker Compose

```bash
docker compose up -d postgres postgres_test
```

Serviços:

- `postgres` em `localhost:5433` (app)
- `postgres_test` em `localhost:5434` (testes)

## 4) Variáveis de ambiente

Copie e ajuste:

```bash
cp .env.example .env
```

Variáveis principais:

- `DATABASE_URL`
- `TEST_DATABASE_URL`

## 5) Rodar migrations

```bash
python -m pip install -r requirements.txt
python -m alembic upgrade head
```

## 6) Iniciar API

```bash
python -m uvicorn app.main:app --reload
```

## 7) Executar testes

```bash
python -m pytest -q
```

## 8) CURLs dos endpoints

### POST /clientes

```bash
curl -X POST "http://127.0.0.1:8000/clientes" \
  -H "Content-Type: application/json" \
  -d '{
    "cliente_nome": "João Silva",
    "cliente_email": "joao.silva@example.com",
    "tipo_solicitacao": "Atualização cadastral",
    "valor_patrimonio": 250000
  }'
```

### POST /webhooks/pipefy/card-updated

```bash
curl -X POST "http://127.0.0.1:8000/webhooks/pipefy/card-updated" \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": "evt_123",
    "card_id": "card_456",
    "cliente_email": "joao.silva@example.com",
    "timestamp": "2026-05-18T12:00:00Z"
  }'
```

## 9) Mapeamento Pipefy (oficial)

Referências oficiais:

- [Cards - Card mutations](https://developers.pipefy.com/reference/cards#card-mutations)

Mutations implementadas com query + variables explícitas:

- `createCard(input: { pipe_id, title, fields_attributes: [{field_id, field_value}] })`
- `updateCardField(input: { card_id, field_id, new_value })`

Mapeamento de `field_id` via contrato de integração (sem `field_1/field_2` fixos finais):

- arquivo: `app/integrations/pipefy/contract.py`
- constante: `PIPEFY_CARD_CONTRACT`
- campos mapeados: `cliente_email`, `status`, `tipo_solicitacao`, `valor_patrimonio`, `prioridade`

Obs.: esta implementação **não chama a API real da Pipefy**; apenas monta payloads GraphQL válidos para integração.

## 10) Visão de Produção (AWS)

Arquitetura recomendada:

- API: API Gateway + Lambda **ou** ECS/Fargate
- Banco: Amazon RDS PostgreSQL
- Desacoplamento webhook: SQS/EventBridge para absorver picos e retry controlado
- Idempotência:
  - Nível aplicação: checagem por `event_id` antes de processar
  - Nível banco: `UNIQUE(event_id)` em `webhook_events`
- Observabilidade:
  - Logs estruturados + métricas em CloudWatch
  - Tracing distribuído com AWS X-Ray
