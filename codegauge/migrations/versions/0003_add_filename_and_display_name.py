"""add filename and display_name columns to submissions

Revision ID: 0003
Revises: 0002
Create Date: 2026-07-15 00:00:00.000000

Adds nullable filename and display_name columns to submissions, backfilling filename values.
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "submissions",
        sa.Column("filename", sa.String(255), nullable=True),
    )
    op.add_column(
        "submissions",
        sa.Column("display_name", sa.String(255), nullable=True),
    )
    
    # Backfill filename values based on the submission language
    op.execute("UPDATE submissions SET filename = 'workspace.py' WHERE language = 'python'")
    op.execute("UPDATE submissions SET filename = 'workspace.java' WHERE language = 'java'")
    op.execute("UPDATE submissions SET filename = 'workspace.cpp' WHERE language = 'cpp'")


def downgrade() -> None:
    op.drop_column("submissions", "display_name")
    op.drop_column("submissions", "filename")
