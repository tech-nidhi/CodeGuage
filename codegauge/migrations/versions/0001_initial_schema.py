"""initial schema

Revision ID: 0001
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ------------------------------------------------------------------ #
    # submissions                                                          #
    # ------------------------------------------------------------------ #
    op.create_table(
        "submissions",
        sa.Column(
            "id",
            UUID(as_uuid=False),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("language", sa.String(20), nullable=False),
        sa.Column("source_code", sa.Text, nullable=False),
        sa.Column(
            "submitted_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("source_hash", sa.String(64), nullable=False),
        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
            server_default=sa.text("'pending'"),
        ),
    )
    op.create_index("idx_submissions_source_hash", "submissions", ["source_hash"])
    op.create_index("idx_submissions_submitted_at", "submissions", ["submitted_at"])

    # ------------------------------------------------------------------ #
    # analysis_results                                                     #
    # ------------------------------------------------------------------ #
    op.create_table(
        "analysis_results",
        sa.Column(
            "id",
            UUID(as_uuid=False),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("submission_id", UUID(as_uuid=False), nullable=False),
        sa.Column(
            "analyzed_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("overall_score", sa.Numeric(5, 2), nullable=True),
        sa.Column("parse_success", sa.Boolean, nullable=False),
        sa.Column("parse_error", sa.Text, nullable=True),
        sa.Column("analyzer_version", sa.String(20), nullable=False),
        sa.ForeignKeyConstraint(
            ["submission_id"],
            ["submissions.id"],
            name="fk_analysis_results_submission_id",
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "idx_analysis_results_submission_id", "analysis_results", ["submission_id"]
    )

    # ------------------------------------------------------------------ #
    # metric_findings                                                      #
    # ------------------------------------------------------------------ #
    op.create_table(
        "metric_findings",
        sa.Column(
            "id",
            UUID(as_uuid=False),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("analysis_result_id", UUID(as_uuid=False), nullable=False),
        sa.Column("metric_name", sa.String(50), nullable=False),
        sa.Column("score", sa.Numeric(5, 2), nullable=True),
        sa.Column(
            "raw_values",
            JSONB,
            nullable=False,
            server_default=sa.text("'{}'"),
        ),
        sa.Column(
            "findings",
            JSONB,
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
        sa.ForeignKeyConstraint(
            ["analysis_result_id"],
            ["analysis_results.id"],
            name="fk_metric_findings_analysis_result_id",
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "idx_metric_findings_result_id", "metric_findings", ["analysis_result_id"]
    )
    op.create_index(
        "idx_metric_findings_metric_name", "metric_findings", ["metric_name"]
    )


def downgrade() -> None:
    op.drop_table("metric_findings")
    op.drop_table("analysis_results")
    op.drop_table("submissions")
