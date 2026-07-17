"""
Aggregator — combines per-metric scores into a single overall score.

Rules:
- Weights are read from config.constants.METRIC_WEIGHTS, not hardcoded here.
- If a metric is missing from the results (analyzer skipped or errored),
  its weight is redistributed proportionally to the present metrics so
  the overall score always reflects 100% of the available evidence.
- The final score is rounded to 2 decimal places.
- A breakdown of weighted contributions is returned alongside the score
  so callers can explain where points were lost.
"""
from __future__ import annotations

from dataclasses import dataclass

from config.constants import METRIC_WEIGHTS
from domain.analysis import MetricResult, QualityReport
from engine.scoring.dimensions import compute_quality_report


@dataclass
class AggregatedScore:
    """
    The result of combining all per-metric scores.
    overall_score is the primary signal; contributions explains it.
    quality_report holds the full composite dimension breakdown.
    """

    overall_score: float                          # 0.00 – 100.00
    contributions: dict[str, float]               # metric_name → weighted score contribution
    effective_weights: dict[str, float]           # metric_name → actual weight used (after redistribution)
    missing_metrics: list[str]                    # metrics that were absent from results
    quality_report: QualityReport | None = None   # populated for successful analyses


def compute(metric_results: list[MetricResult]) -> AggregatedScore:
    """
    Compute the overall score from a list of MetricResults.

    Args:
        metric_results: Results from each analyzer. May be a subset of all
                        configured metrics if some analyzers were skipped.

    Returns:
        AggregatedScore with the weighted overall score and a breakdown.
    """
    result_by_name = {r.metric_name: r for r in metric_results}

    present_metrics = {
        name: weight
        for name, weight in METRIC_WEIGHTS.items()
        if name in result_by_name
    }
    missing_metrics = [name for name in METRIC_WEIGHTS if name not in result_by_name]

    # Redistribute weights if any metrics are missing
    total_present_weight = sum(present_metrics.values())

    if total_present_weight == 0:
        # No metrics at all — return neutral score
        return AggregatedScore(
            overall_score=0.0,
            contributions={},
            effective_weights={},
            missing_metrics=missing_metrics,
            quality_report=None,
        )

    effective_weights = {
        name: weight / total_present_weight
        for name, weight in present_metrics.items()
    }

    contributions: dict[str, float] = {}
    overall_score = 0.0

    for name, eff_weight in effective_weights.items():
        metric_score = result_by_name[name].score
        contribution = metric_score * eff_weight
        contributions[name] = round(contribution, 4)
        overall_score += contribution

    quality_report = compute_quality_report(metric_results)

    return AggregatedScore(
        overall_score=round(overall_score, 2),
        contributions=contributions,
        effective_weights={k: round(v, 4) for k, v in effective_weights.items()},
        missing_metrics=missing_metrics,
        quality_report=quality_report,
    )
