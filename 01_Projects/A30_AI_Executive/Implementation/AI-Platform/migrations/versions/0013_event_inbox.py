"""Add a tenant-scoped durable inbox for JetStream event receipts.

Revision ID: 0013_event_inbox
Revises: 0012_outbox_consumer_ack
"""
from __future__ import annotations

from alembic import op

revision = "0013_event_inbox"
down_revision = "0012_outbox_consumer_ack"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS inbox_events (
            consumer_name TEXT NOT NULL,
            event_id UUID NOT NULL,
            tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            event_type TEXT NOT NULL,
            source TEXT NOT NULL,
            subject TEXT NOT NULL,
            correlation_id TEXT NOT NULL,
            payload JSONB NOT NULL,
            received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            PRIMARY KEY (consumer_name, tenant_id, event_id)
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_inbox_events_tenant_received "
        "ON inbox_events (tenant_id, received_at)"
    )
    op.execute("ALTER TABLE inbox_events ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE inbox_events FORCE ROW LEVEL SECURITY")
    op.execute("DROP POLICY IF EXISTS tenant_isolation ON inbox_events")
    op.execute(
        """
        CREATE POLICY tenant_isolation ON inbox_events
            USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
            WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
        """
    )
    # The core migration grants broad default privileges; reduce them explicitly.
    op.execute("REVOKE ALL PRIVILEGES ON inbox_events FROM ai_app_user")
    op.execute("GRANT SELECT, INSERT ON inbox_events TO ai_app_user")


def downgrade() -> None:
    # Preserve durable event receipts during application rollback.
    pass
