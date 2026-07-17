"""
Outbound response schemas — Pydantic models for all API responses.

Every endpoint returns an Envelope[T]. This ensures clients always get
a consistent shape regardless of success or failure.
"""
from __future__ import annotations

import re
from typing import Generic, TypeVar

from pydantic import BaseModel

from domain.analysis import AnalysisResult
from domain.submission import Submission

T = TypeVar("T")


# Helper for display name inference
def infer_display_name(source_code: str, language: str) -> str:
    if not source_code.strip():
        return f"{language.capitalize()} Submission"

    # 1. Class declarations
    class_match = re.search(r"\bclass\s+([a-zA-Z_][a-zA-Z0-9_]*)", source_code)
    if class_match:
        return class_match.group(1)

    # 2. Function/Method declarations
    if language == "python":
        func_match = re.search(r"\bdef\s+([a-zA-Z_][a-zA-Z0-9_]*)", source_code)
        if func_match:
            return func_match.group(1)
    else:
        func_match = re.search(
            r"\b[a-zA-Z_][a-zA-Z0-9_<>\s]*\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^)]*\)\s*\{",
            source_code,
        )
        if func_match:
            return func_match.group(1)

    return f"{language.capitalize()} Submission"


# ---------------------------------------------------------------------------
# Envelope
# ---------------------------------------------------------------------------

class ErrorDetail(BaseModel):
    code: str
    message: str


class Envelope(BaseModel, Generic[T]):
    success: bool
    data: T | None = None
    error: ErrorDetail | None = None

    @classmethod
    def ok(cls, data: T) -> "Envelope[T]":
        return cls(success=True, data=data, error=None)

    @classmethod
    def fail(cls, code: str, message: str) -> "Envelope[None]":
        return cls(success=False, data=None, error=ErrorDetail(code=code, message=message))


# ---------------------------------------------------------------------------
# Submission responses
# ---------------------------------------------------------------------------

class SubmissionCreatedData(BaseModel):
    submission_id: str
    status: str


class SubmissionData(BaseModel):
    submission_id: str
    language: str
    status: str
    submitted_at: str  # ISO8601
    filename: str | None = None
    display_name: str | None = None


# ---------------------------------------------------------------------------
# Result responses — raw metrics
# ---------------------------------------------------------------------------

class FindingOut(BaseModel):
    type: str
    severity: str
    message: str
    line: int | None = None
    symbol: str | None = None


class MetricResultOut(BaseModel):
    metric_name: str
    score: float
    raw_values: dict
    findings: list[FindingOut]


# ---------------------------------------------------------------------------
# Result responses — dimension / quality report
# ---------------------------------------------------------------------------

class DimensionScoreOut(BaseModel):
    name: str
    score: float
    label: str
    summary: str
    contributing_metrics: dict[str, float]
    metric_weights: dict[str, float]
    top_issues: list[str]


class QualityReportOut(BaseModel):
    dimensions: dict[str, DimensionScoreOut]


class AnalysisResultData(BaseModel):
    submission_id: str
    overall_score: float | None
    parse_success: bool
    parse_error: str | None
    analyzer_version: str
    analyzed_at: str  # ISO8601
    metrics: list[MetricResultOut]
    quality_report: QualityReportOut | None = None
    filename: str | None = None
    display_name: str | None = None


# ---------------------------------------------------------------------------
# Health response
# ---------------------------------------------------------------------------

class HealthData(BaseModel):
    status: str          # "ok" | "degraded"
    db: str              # "ok" | "unreachable"
    version: str
    registered_analyzers: list[str]


# ---------------------------------------------------------------------------
# Mappers — domain types → response shapes
# ---------------------------------------------------------------------------

def submission_to_created(sub: Submission) -> SubmissionCreatedData:
    return SubmissionCreatedData(
        submission_id=sub.id,
        status=sub.status.value,
    )


def submission_to_data(sub: Submission) -> SubmissionData:
    display_name = sub.display_name
    if not display_name:
        display_name = infer_display_name(sub.source_code, sub.language.value)

    return SubmissionData(
        submission_id=sub.id,
        language=sub.language.value,
        status=sub.status.value,
        submitted_at=sub.submitted_at.isoformat(),
        filename=sub.filename,
        display_name=display_name,
    )


def analysis_result_to_data(
    result: AnalysisResult, submission: Submission | None = None
) -> AnalysisResultData:
    quality_report_out: QualityReportOut | None = None
    if result.quality_report is not None:
        quality_report_out = QualityReportOut(
            dimensions={
                key: DimensionScoreOut(
                    name=dim.name,
                    score=round(dim.score, 2),
                    label=dim.label,
                    summary=dim.summary,
                    contributing_metrics={k: SaVal for k, v in dim.contributing_metrics.items() for SaVal in [round(v, 2)]},
                    metric_weights={k: round(v, 4) for k, v in dim.metric_weights.items()},
                    top_issues=dim.top_issues,
                )
                for key, dim in result.quality_report.dimensions.items()
            }
        )

    filename = submission.filename if submission else None
    display_name = submission.display_name if submission else None
    if submission and not display_name:
        display_name = infer_display_name(submission.source_code, submission.language.value)

    return AnalysisResultData(
        submission_id=result.submission_id,
        overall_score=result.overall_score,
        parse_success=result.parse_success,
        parse_error=result.parse_error,
        analyzer_version=result.analyzer_version,
        analyzed_at=result.analyzed_at.isoformat(),
        metrics=[
            MetricResultOut(
                metric_name=m.metric_name,
                score=round(m.score, 2),
                raw_values=m.raw_values,
                findings=[
                    FindingOut(
                        type=f.type,
                        severity=f.severity.value,
                        message=f.message,
                        line=f.line,
                        symbol=f.symbol,
                    )
                    for f in m.findings
                ],
            )
            for m in result.metrics
        ],
        quality_report=quality_report_out,
        filename=filename,
        display_name=display_name,
    )
