"""create clientes and webhook_events

Revision ID: 0001_create_tables
Revises:
Create Date: 2026-05-25 11:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001_create_tables"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "clientes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cliente_nome", sa.String(length=255), nullable=False),
        sa.Column("cliente_email", sa.String(length=255), nullable=False),
        sa.Column("tipo_solicitacao", sa.String(length=255), nullable=False),
        sa.Column("valor_patrimonio", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("status", sa.String(length=100), nullable=False),
        sa.Column("prioridade", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_clientes_id", "clientes", ["id"], unique=False)
    op.create_index("ix_clientes_cliente_email", "clientes", ["cliente_email"], unique=True)

    op.create_table(
        "webhook_events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("event_id", sa.String(length=255), nullable=False),
        sa.Column("card_id", sa.String(length=255), nullable=False),
        sa.Column("cliente_email", sa.String(length=255), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("event_id", name="uq_webhook_events_event_id"),
    )
    op.create_index("ix_webhook_events_id", "webhook_events", ["id"], unique=False)
    op.create_index("ix_webhook_events_event_id", "webhook_events", ["event_id"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_webhook_events_event_id", table_name="webhook_events")
    op.drop_index("ix_webhook_events_id", table_name="webhook_events")
    op.drop_table("webhook_events")

    op.drop_index("ix_clientes_cliente_email", table_name="clientes")
    op.drop_index("ix_clientes_id", table_name="clientes")
    op.drop_table("clientes")
