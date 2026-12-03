"""One-off scrub: redact API keys leaked into error_detail via upstream URLs.

Older embedding failures stored the upstream error verbatim, including the
request URL whose query string carried the provider API key (?key=...).
The API now scrubs secrets before persisting, but existing rows still hold
the old key. Replace any key=... query parameter with key=[redacted] in
error_detail on the three tables that carry it, preserving the diagnostic
(HTTP status, quota message) while removing the secret.

Revision ID: 0020_scrub_error_detail_secrets
Revises: 0019_conversation_reads
"""
from __future__ import annotations

from alembic import op

revision = "0020_scrub_error_detail_secrets"
down_revision = "0019_conversation_reads"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for table in ("documents", "tasks", "skill_runs"):
        op.execute(
            f"""
            UPDATE {table}
            SET error_detail = regexp_replace(error_detail, 'key=[^&\\s]+', 'key=[redacted]', 'g')
            WHERE error_detail LIKE '%key=%';
            """
        )


def downgrade() -> None:
    # Redaction is intentionally irreversible: the removed values were secrets.
    pass
