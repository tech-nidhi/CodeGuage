"""
Dimension scorer — converts 7 raw MetricResults into a QualityReport.

Produces four DimensionScores:
  - readability      (naming, nesting, functions)
  - maintainability  (duplication, cohesion, functions, edge_cases)
  - complexity       (complexity, nesting)
  - overall_quality  (weighted blend of the three above)

Design rules
------------
1. Every score is 0–100 and fully deterministic. Same inputs → same outputs, always.
2. All weights live in config.constants. No magic numbers in this file.
3. If a metric is missing from the input (analyzer errored or was skipped),
   its weight is redistributed proportionally across the present metrics for
   that dimension, so a single absent metric never silently drags a dimension
   score to zero.
4. The explanation engine (explanations.py) is called by this module.
   This module owns computation; the explanation module owns text.
"""
from __future__ import annotations

from config.constants import DIMENSION_METRIC_WEIGHTS, DIMENSION_WEIGHTS, SCORE_BANDS
from domain.analysis import DimensionScore, MetricResult, QualityReport
from engine.scoring import explanations


def compute_quality_report(metric_results: list[MetricResult]) -> QualityReport:
    """
    Entry point. Accepts the full list of MetricResults produced by the
    analysis pipeline and returns a populated QualityReport.

    Args:
        metric_results: Output of all analyzers. May be a partial list if
                        some analyzers were skipped or failed.

    Returns:
        QualityReport with readability, maintainability, complexity, and
        overall_quality DimensionScores.
    """
    scores_by_name = {r.metric_name: r.score for r in metric_results}

    readability    = _score_dimension("readability",    scores_by_name)
    maintainability = _score_dimension("maintainability", scores_by_name)
    complexity      = _score_dimension("complexity",     scores_by_name)
    overall_quality = _score_overall(readability, maintainability, complexity)

    return QualityReport(
        dimensions={
            "readability":     readability,
            "maintainability": maintainability,
            "complexity":      complexity,
            "overall_quality": overall_quality,
        }
    )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _score_dimension(
    dimension_name: str,
    scores_by_name: dict[str, float],
) -> DimensionScore:
    """
    Compute a single DimensionScore from raw metric scores.

    Steps:
    1. Look up the configured metric→weight mapping for this dimension.
    2. Filter to metrics that are present in scores_by_name.
    3. Redistribute weights proportionally if any metrics are absent.
    4. Compute the weighted average score.
    5. Build the DimensionScore with label, summary, and top_issues.
    """
    configured_weights: dict[str, float] = DIMENSION_METRIC_WEIGHTS[dimension_name]

    # Separate present from absent metrics
    present: dict[str, float] = {
        metric: weight
        for metric, weight in configured_weights.items()
        if metric in scores_by_name
    }

    if not present:
        # No contributing metrics available at all — score 0
        return DimensionScore(
            name=dimension_name,
            score=0.0,
            label=_band_label(0.0),
            summary=f"No data available for {dimension_name} scoring.",
            contributing_metrics={},
            metric_weights={},
            top_issues=[f"All metrics for {dimension_name} were unavailable."],
        )

    # Redistribute weights so they always sum to 1.0
    total_weight = sum(present.values())
    effective_weights = {m: w / total_weight for m, w in present.items()}

    # Weighted average
    score = sum(
        scores_by_name[metric] * eff_w
        for metric, eff_w in effective_weights.items()
    )
    score = max(0.0, min(100.0, score))

    contributing = {m: scores_by_name[m] for m in present}
    label = _band_label(score)
    top_issues = _extract_top_issues(dimension_name, contributing, effective_weights)
    summary = explanations.dimension_summary(dimension_name, score, contributing, top_issues)

    return DimensionScore(
        name=dimension_name,
        score=round(score, 2),
        label=label,
        summary=summary,
        contributing_metrics=contributing,
        metric_weights={k: round(v, 4) for k, v in effective_weights.items()},
        top_issues=top_issues,
    )


def _score_overall(
    readability: DimensionScore,
    maintainability: DimensionScore,
    complexity: DimensionScore,
) -> DimensionScore:
    """
    Blend the three primary dimensions into a single overall quality score.
    Uses DIMENSION_WEIGHTS from constants.
    """
    dimension_scores = {
        "readability":     readability.score,
        "maintainability": maintainability.score,
        "complexity":      complexity.score,
    }

    # Redistribute if a dimension was zeroed due to missing data
    configured = DIMENSION_WEIGHTS
    total_weight = sum(configured.values())
    effective_weights = {k: v / total_weight for k, v in configured.items()}

    score = sum(
        dimension_scores[dim] * w
        for dim, w in effective_weights.items()
    )
    score = max(0.0, min(100.0, score))

    label = _band_label(score)
    top_issues = _overall_top_issues(readability, maintainability, complexity)
    summary = explanations.overall_summary(score, readability, maintainability, complexity, top_issues)

    return DimensionScore(
        name="overall_quality",
        score=round(score, 2),
        label=label,
        summary=summary,
        contributing_metrics=dimension_scores,
        metric_weights={k: round(v, 4) for k, v in effective_weights.items()},
        top_issues=top_issues,
    )


def _band_label(score: float) -> str:
    """Map a 0–100 score to its human-readable band label using SCORE_BANDS."""
    for threshold, label in SCORE_BANDS:
        if score >= threshold:
            return label
    return SCORE_BANDS[-1][1]  # fallback: lowest band


def _extract_top_issues(
    dimension_name: str,
    contributing: dict[str, float],
    effective_weights: dict[str, float],
) -> list[str]:
    """
    Identify the top weakest metrics (weighted impact, worst first).
    Returns up to 3 plain-English issue strings.
    Only surfaces metrics whose score is below 75 (i.e., below "Good").
    """
    # Sort metrics by their weighted contribution to the score loss
    # loss = (100 - score) * weight  — higher = bigger drag on the dimension
    scored_issues: list[tuple[float, str]] = []
    for metric, score in contributing.items():
        if score < 75.0:
            loss = (100.0 - score) * effective_weights.get(metric, 0.0)
            issue_text = explanations.metric_issue_text(dimension_name, metric, score)
            if issue_text:
                scored_issues.append((loss, issue_text))

    # Most impactful first
    scored_issues.sort(key=lambda x: x[0], reverse=True)
    return [text for _, text in scored_issues[:3]]


def _overall_top_issues(
    readability: DimensionScore,
    maintainability: DimensionScore,
    complexity: DimensionScore,
) -> list[str]:
    """
    Collect the single most impactful issue from each dimension that
    scored below 75, ordered by dimension score ascending (worst first).
    """
    dims = [
        ("readability",     readability),
        ("maintainability", maintainability),
        ("complexity",      complexity),
    ]
    # Sort by score ascending so worst dimension surfaces first
    dims.sort(key=lambda x: x[1].score)

    issues: list[str] = []
    for _, dim in dims:
        if dim.score < 75.0 and dim.top_issues:
            issues.append(dim.top_issues[0])
        if len(issues) == 3:
            break
    return issues
