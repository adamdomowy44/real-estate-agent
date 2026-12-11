"""llm_usage ledger for per-workspace daily budget enforcement (U-14)

Revision ID: 0002_llm_usage
Revises: 0001_identity_core
Create Date: 2026-12-11

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0002_llm_usage"
down_revision: str | None = "0001_identity_core"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "llm_usage",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "workspace_id",
            sa.Uuid(),
            sa.ForeignKey("workspaces.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("model", sa.String(120), nullable=False),
        sa.Column("prompt_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("completion_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("usd", sa.Numeric(12, 6), nullable=False, server_default="0"),
        sa.Column("trace_id", sa.Uuid(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_llm_usage_workspace_id", "llm_usage", ["workspace_id"])
    op.create_index("ix_llm_usage_day", "llm_usage", ["day"])


def downgrade() -> None:
    op.drop_index("ix_llm_usage_day", table_name="llm_usage")
    op.drop_index("ix_llm_usage_workspace_id", table_name="llm_usage")
    op.drop_table("llm_usage")
