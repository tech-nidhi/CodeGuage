"""
SQLAlchemy Core table definitions — the single source of truth for the DB schema.

These Table objects are used by:
- Repository modules (for queries)
- Alembic migrations (via the metadata object)

No ORM mappers. No class inheritance from Base. Just explicit tables.
"""
from __future__ import annotations

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

metadata = MetaData()

submissions = Table(
    "submissions",
    metadata,
    Column(
        "id",
        UUID(as_uuid=False),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    ),
    Column("language", String(20), nullable=False),
    Column("source_code", Text, nullable=False),
    Column(
        "submitted_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    ),
    Column("source_hash", String(64), nullable=False),
    Column("status", String(20), nullable=False, server_default=text("'pending'")),
    Column("filename", String(255), nullable=True),
    Column("display_name", String(255), nullable=True),
)

analysis_results = Table(
    "analysis_results",
    metadata,
    Column(
        "id",
        UUID(as_uuid=False),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    ),
    Column("submission_id", UUID(as_uuid=False), nullable=False),
    Column(
        "analyzed_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    ),
    Column("overall_score", Numeric(5, 2), nullable=True),
    Column("parse_success", Boolean, nullable=False),
    Column("parse_error", Text, nullable=True),
    Column("analyzer_version", String(20), nullable=False),
    # Added in migration 0002 — nullable so pre-existing rows are compatible
    Column("quality_report", JSONB, nullable=True),
)

metric_findings = Table(
    "metric_findings",
    metadata,
    Column(
        "id",
        UUID(as_uuid=False),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    ),
    Column("analysis_result_id", UUID(as_uuid=False), nullable=False),
    Column("metric_name", String(50), nullable=False),
    Column("score", Numeric(5, 2), nullable=True),
    Column("raw_values", JSONB, nullable=False, server_default=text("'{}'")),
    Column("findings", JSONB, nullable=False, server_default=text("'[]'")),
)
