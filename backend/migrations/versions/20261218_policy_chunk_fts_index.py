"""Add a PostgreSQL full-text index for policy chunks.

Revision ID: 20261218_policy_fts
Revises: 03f4e8b4ce77
"""

from collections.abc import Sequence

from alembic import op

revision: str = "20261218_policy_fts"
down_revision: str | Sequence[str] | None = "03f4e8b4ce77"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_policy_chunks_content_fts "
        "ON policy_chunks USING GIN (to_tsvector('english', content))"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_policy_chunks_content_fts")
