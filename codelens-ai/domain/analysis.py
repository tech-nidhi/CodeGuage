"""
Analysis result domain types.
Pure Python dataclasses. No imports from any other internal module.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


# ---------------------------------------------------------------------------
# Dimension scoring types
# ---------------------------------------------------------------------------

@dataclass
class DimensionScore:
    """
    A single composite dimension score derived from one or more raw metrics.

    Fields
    ------
    name : str
        Machine-readable dimension key — one of "readability", "maintainability",
        "complexity", "overall_quality".
    score : float
        0.0 – 100.0. Always set; never None (even on parse failure dimensions
        are omitted entirely rather than zeroed).
    label : str
        Human-readable band — "Excellent", "Good", "Needs Improvement",
        "Poor", "Critical". Derived deterministically from score.
    summary : str
        One-sentence plain-English summary produced deterministically from
        the metric inputs. AI-free. Phase 3 will optionally replace this.
    contributing_metrics : dict[str, float]
        The raw metric scores that fed into this dimension score.
        Keys are metric names; values are the scores used (0–100).
    metric_weights : dict[str, float]
        The effective weight each contributing metric had in this dimension.
        Useful for explaining *why* a score landed where it did.
    top_issues : list[str]
        Up to 3 short plain-English statements naming the biggest problems.
        Empty when the score is Excellent or Good.
    """
    name: str
    score: float
    label: str
    summary: str
    contributing_metrics: dict[str, float] = field(default_factory=dict)
    metric_weights: dict[str, float] = field(default_factory=dict)
    top_issues: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "score": round(self.score, 2),
            "label": self.label,
            "summary": self.summary,
            "contributing_metrics": {k: round(v, 2) for k, v in self.contributing_metrics.items()},
            "metric_weights": {k: round(v, 4) for k, v in self.metric_weights.items()},
            "top_issues": self.top_issues,
        }


@dataclass
class QualityReport:
    """
    The full composite scoring report for one submission.

    Contains the three primary dimension scores plus the derived overall
    quality score. Sits alongside the raw MetricResults in AnalysisResult.

    The overall_quality DimensionScore is always present as a fourth entry
    in `dimensions` (key "overall_quality") so callers have a single list
    to iterate rather than separate fields.
    """
    dimensions: dict[str, DimensionScore] = field(default_factory=dict)

    @property
    def readability(self) -> DimensionScore | None:
        return self.dimensions.get("readability")

    @property
    def maintainability(self) -> DimensionScore | None:
        return self.dimensions.get("maintainability")

    @property
    def complexity(self) -> DimensionScore | None:
        return self.dimensions.get("complexity")

    @property
    def overall_quality(self) -> DimensionScore | None:
        return self.dimensions.get("overall_quality")

    def to_dict(self) -> dict:
        return {key: dim.to_dict() for key, dim in self.dimensions.items()}


@dataclass
class Finding:
    """
    A single actionable observation produced by an analyzer.
    Tied to a specific location in the source code where possible.
    """

    type: str             # machine-readable finding type, e.g. "high_complexity"
    severity: Severity
    message: str          # human-readable description
    line: int | None = None   # 1-indexed source line, None if not line-specific
    symbol: str | None = None  # function/class name the finding relates to, if applicable

    def to_dict(self) -> dict:
        return {
            "type": self.type,
            "severity": self.severity.value,
            "message": self.message,
            "line": self.line,
            "symbol": self.symbol,
        }


@dataclass
class MetricResult:
    """
    The output of a single analyzer for one submission.
    raw_values holds the concrete measurements; findings holds actionable observations.
    """

    metric_name: str              # matches a key in METRIC_WEIGHTS
    score: float                  # 0.0 – 100.0
    raw_values: dict              # analyzer-specific measurements
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "metric_name": self.metric_name,
            "score": round(self.score, 2),
            "raw_values": self.raw_values,
            "findings": [f.to_dict() for f in self.findings],
        }


@dataclass
class AnalysisResult:
    """
    The complete result of running the analysis pipeline on one submission.
    Created by the engine, persisted by the repository, returned by the API.
    """

    id: str
    submission_id: str
    analyzed_at: datetime
    analyzer_version: str
    parse_success: bool
    overall_score: float | None        # None when parse_success is False
    metrics: list[MetricResult] = field(default_factory=list)
    parse_error: str | None = None     # populated when parse_success is False
    quality_report: QualityReport | None = None  # None when parse_success is False

    @classmethod
    def create_success(
        cls,
        submission_id: str,
        analyzer_version: str,
        overall_score: float,
        metrics: list[MetricResult],
        quality_report: QualityReport | None = None,
    ) -> "AnalysisResult":
        return cls(
            id=str(uuid.uuid4()),
            submission_id=submission_id,
            analyzed_at=datetime.now(tz=timezone.utc),
            analyzer_version=analyzer_version,
            parse_success=True,
            overall_score=overall_score,
            metrics=metrics,
            quality_report=quality_report,
        )

    @classmethod
    def create_failure(
        cls,
        submission_id: str,
        analyzer_version: str,
        parse_error: str,
    ) -> "AnalysisResult":
        return cls(
            id=str(uuid.uuid4()),
            submission_id=submission_id,
            analyzed_at=datetime.now(tz=timezone.utc),
            analyzer_version=analyzer_version,
            parse_success=False,
            overall_score=None,
            parse_error=parse_error,
        )
