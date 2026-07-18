"""
ResultsRepository — all reads and writes for analysis_results and metric_findings.

Rules:
- Saving an AnalysisResult is a two-step write (results row + findings rows),
  wrapped in a single transaction so they are always consistent.
- All methods return domain types, not SQLAlchemy rows.
"""
from __future__ import annotations

import logging
from datetime import timezone

from sqlalchemy import select
from sqlalchemy.engine import Engine

from domain.analysis import (
    AnalysisResult,
    DimensionScore,
    Finding,
    MetricResult,
    QualityReport,
    Severity,
)
from domain.errors import NotFoundError
from repository.models import analysis_results, metric_findings

logger = logging.getLogger(__name__)


class ResultsRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    def save(self, result: AnalysisResult) -> None:
        """
        Persist an AnalysisResult and all its MetricResults atomically.
        Both tables are written in a single transaction.
        """
        quality_report_data = (
            result.quality_report.to_dict()
            if result.quality_report is not None
            else None
        )

        with self._engine.begin() as conn:
            conn.execute(
                analysis_results.insert().values(
                    id=result.id,
                    submission_id=result.submission_id,
                    analyzed_at=result.analyzed_at,
                    overall_score=result.overall_score,
                    parse_success=result.parse_success,
                    parse_error=result.parse_error,
                    analyzer_version=result.analyzer_version,
                    quality_report=quality_report_data,
                )
            )

            for metric in result.metrics:
                conn.execute(
                    metric_findings.insert().values(
                        analysis_result_id=result.id,
                        metric_name=metric.metric_name,
                        score=metric.score,
                        raw_values=metric.raw_values,
                        findings=[f.to_dict() for f in metric.findings],
                    )
                )

        logger.debug(
            "analysis result saved",
            extra={
                "result_id": result.id,
                "submission_id": result.submission_id,
                "metrics_count": len(result.metrics),
                "has_quality_report": quality_report_data is not None,
            },
        )

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_by_submission_id(self, submission_id: str) -> AnalysisResult:
        """
        Fetch the AnalysisResult for a given submission, including all metrics.

        Raises:
            NotFoundError: if no result exists for this submission.
        """
        with self._engine.connect() as conn:
            result_row = conn.execute(
                select(analysis_results).where(
                    analysis_results.c.submission_id == submission_id
                )
            ).fetchone()

            if result_row is None:
                raise NotFoundError(resource="AnalysisResult", resource_id=submission_id)

            metric_rows = conn.execute(
                select(metric_findings).where(
                    metric_findings.c.analysis_result_id == str(result_row.id)
                )
            ).fetchall()

        metrics = [_row_to_metric_result(row) for row in metric_rows]
        return _row_to_analysis_result(result_row, metrics)


# ---------------------------------------------------------------------------
# Row mappers — SQLAlchemy rows → domain types
# ---------------------------------------------------------------------------

def _row_to_analysis_result(row, metrics: list[MetricResult]) -> AnalysisResult:
    analyzed_at = row.analyzed_at
    if analyzed_at.tzinfo is None:
        analyzed_at = analyzed_at.replace(tzinfo=timezone.utc)

    quality_report = _dict_to_quality_report(row.quality_report) if row.quality_report else None

    return AnalysisResult(
        id=str(row.id),
        submission_id=str(row.submission_id),
        analyzed_at=analyzed_at,
        analyzer_version=row.analyzer_version,
        parse_success=row.parse_success,
        overall_score=float(row.overall_score) if row.overall_score is not None else None,
        metrics=metrics,
        parse_error=row.parse_error,
        quality_report=quality_report,
    )


def _row_to_metric_result(row) -> MetricResult:
    findings = [_dict_to_finding(f) for f in (row.findings or [])]
    return MetricResult(
        metric_name=row.metric_name,
        score=float(row.score) if row.score is not None else 0.0,
        raw_values=row.raw_values or {},
        findings=findings,
    )


def _dict_to_finding(d: dict) -> Finding:
    return Finding(
        type=d.get("type", "unknown"),
        severity=Severity(d.get("severity", "info")),
        message=d.get("message", ""),
        line=d.get("line"),
        symbol=d.get("symbol"),
    )


def _dict_to_quality_report(data: dict) -> QualityReport:
    """Rehydrate a QualityReport from its JSONB dict representation."""
    dimensions: dict[str, DimensionScore] = {}
    for key, dim_data in data.items():
        dimensions[key] = DimensionScore(
            name=dim_data.get("name", key),
            score=float(dim_data.get("score", 0.0)),
            label=dim_data.get("label", ""),
            summary=dim_data.get("summary", ""),
            contributing_metrics={
                k: float(v) for k, v in dim_data.get("contributing_metrics", {}).items()
            },
            metric_weights={
                k: float(v) for k, v in dim_data.get("metric_weights", {}).items()
            },
            top_issues=dim_data.get("top_issues", []),
        )
    return QualityReport(dimensions=dimensions)
