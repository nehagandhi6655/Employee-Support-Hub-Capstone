"""Add nullable provider usage and retrieval timing fields.

Revision ID: 72a6c4319e11
Revises: 584a11bdb669
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "72a6c4319e11"
down_revision: str | Sequence[str] | None = "584a11bdb669"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("ai_request_logs") as batch_op:
        batch_op.alter_column(
            "prompt_tokens",
            existing_type=sa.Integer(),
            nullable=True,
        )
        batch_op.alter_column(
            "completion_tokens",
            existing_type=sa.Integer(),
            nullable=True,
        )
        batch_op.add_column(
            sa.Column("retrieval_duration_ms", sa.Integer(), nullable=True),
        )


def downgrade() -> None:
    op.execute(
        "UPDATE ai_request_logs SET prompt_tokens = 0 WHERE prompt_tokens IS NULL"
    )
    op.execute(
        "UPDATE ai_request_logs SET completion_tokens = 0 "
        "WHERE completion_tokens IS NULL"
    )
    with op.batch_alter_table("ai_request_logs") as batch_op:
        batch_op.drop_column("retrieval_duration_ms")
        batch_op.alter_column(
            "completion_tokens",
            existing_type=sa.Integer(),
            nullable=False,
        )
        batch_op.alter_column(
            "prompt_tokens",
            existing_type=sa.Integer(),
            nullable=False,
        )
