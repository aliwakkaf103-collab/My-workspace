"""Add tenant-scoped event dead letters and stop replaying terminal failures.

Revision ID: 0014_event_dead_letters
Revises: 0013_event_inbox
"""
from __future__ import annotations

from alembic import op

revision = "0014_event_dead_letters"
down_revision = "0013_event_inbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE outbox_events "
        "ADD COLUMN IF NOT EXISTS dead_lettered_at TIMESTAMPTZ"
    )
    op.execute("DROP INDEX IF EXISTS idx_outbox_unacked_due")
    op.execute(
        """
        CREATE INDEX idx_outbox_unacked_due
        ON outbox_events (tenant_id, next_attempt_at, created_at)
        WHERE consumer_acknowledged_at IS NULL AND dead_lettered_at IS NULL
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS event_dead_letters (
            consumer_name TEXT NOT NULL,
            tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            dedupe_key TEXT NOT NULL,
            event_id TEXT,
            event_type TEXT NOT NULL,
            subject TEXT NOT NULL,
            payload TEXT NOT NULL,
            payload_sha256 TEXT NOT NULL,
            error_type TEXT NOT NULL,
            delivery_count INTEGER NOT NULL CHECK (delivery_count > 0),
            dead_lettered_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            PRIMARY KEY (consumer_name, tenant_id, dedupe_key)
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_event_dead_letters_tenant_time "
        "ON event_dead_letters (tenant_id, dead_lettered_at)"
    )
    op.execute("ALTER TABLE event_dead_letters ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE event_dead_letters FORCE ROW LEVEL SECURITY")
    op.execute("DROP POLICY IF EXISTS tenant_isolation ON event_dead_letters")
    op.execute(
        """
        CREATE POLICY tenant_isolation ON event_dead_letters
            USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
            WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
        """
    )
    # The worker can append records but cannot read or delete potentially sensitive payloads.
    # The core migration grants broad default privileges; keep dead-letter payloads unreadable.
    op.execute("REVOKE ALL PRIVILEGES ON event_dead_letters FROM ai_app_user")
    op.execute("GRANT INSERT ON event_dead_letters TO ai_app_user")
    # PostgreSQL requires SELECT on the conflict key for INSERT ... ON CONFLICT DO NOTHING.
    # Keep that metadata visible while the potentially sensitive payload remains unreadable.
    op.execute("GRANT SELECT (consumer_name, tenant_id, dedupe_key) ON event_dead_letters TO ai_app_user")


def downgrade() -> None:
    # Preserve failure evidence and delivery-state metadata during application rollback.
    pass
