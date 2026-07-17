"""add quality_report column to analysis_results

Revision ID: 0002
Revises: 0001
Create Date: 2024-01-02 00:00:00.000000

Adds a nullable JSONB column `quality_report` to `analysis_results`.
Nullable so that rows created before this migration (and rows for failed
parse submissions) are compatible without backfilling.
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "analysis_results",
        sa.Column("quality_report", JSONB, nullable=True),
    )


def downgrade() -> None:
    op.drop_column("analysis_results", "quality_report")
