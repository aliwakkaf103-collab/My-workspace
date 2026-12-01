"""Add durable consumer acknowledgement and replay metadata to outbox events.

Revision ID: 0012_outbox_consumer_ack
Revises: 0011_user_token_version
"""
from __future__ import annotations

from alembic import op

revision = "0012_outbox_consumer_ack"
down_revision = "0011_user_token_version"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE outbox_events "
        "ADD COLUMN IF NOT EXISTS consumer_acknowledged_at TIMESTAMPTZ"
    )
    op.execute(
        "ALTER TABLE outbox_events "
        "ADD COLUMN IF NOT EXISTS stream_message_id TEXT"
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_outbox_unacked_due
        ON outbox_events (tenant_id, next_attempt_at, created_at)
        WHERE consumer_acknowledged_at IS NULL
        """
    )


def downgrade() -> None:
    # Preserve delivery/acknowledgement evidence if an application rollback occurs.
    pass
