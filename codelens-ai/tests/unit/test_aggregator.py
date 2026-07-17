"""Unit tests for the scoring aggregator."""
from __future__ import annotations

import pytest

from domain.analysis import MetricResult
from engine.scoring.aggregator import compute


def make_metric(name: str, score: float) -> MetricResult:
    return MetricResult(metric_name=name, score=score, raw_values={}, findings=[])


ALL_METRICS = ["complexity", "naming", "functions", "nesting", "edge_cases", "duplication", "cohesion"]


class TestFullSet:
    def test_all_100_scores_gives_100_overall(self):
        metrics = [make_metric(name, 100.0) for name in ALL_METRICS]
        result = compute(metrics)
        assert result.overall_score == 100.0

    def test_all_zero_scores_gives_zero_overall(self):
        metrics = [make_metric(name, 0.0) for name in ALL_METRICS]
        result = compute(metrics)
        assert result.overall_score == 0.0

    def test_overall_score_is_within_range(self):
        import random
        random.seed(42)
        metrics = [make_metric(name, random.uniform(0, 100)) for name in ALL_METRICS]
        result = compute(metrics)
        assert 0.0 <= result.overall_score <= 100.0

    def test_contributions_sum_to_overall_score(self):
        metrics = [make_metric(name, 80.0) for name in ALL_METRICS]
        result = compute(metrics)
        total = sum(result.contributions.values())
        assert abs(total - result.overall_score) < 0.01


class TestMissingMetrics:
    def test_missing_metrics_listed(self):
        metrics = [make_metric("complexity", 100.0)]
        result = compute(metrics)
        assert "naming" in result.missing_metrics

    def test_weights_redistributed_when_metric_missing(self):
        # Only complexity present — should still produce a valid score
        metrics = [make_metric("complexity", 60.0)]
        result = compute(metrics)
        assert result.overall_score == 60.0  # 100% weight goes to complexity
        assert result.effective_weights["complexity"] == 1.0

    def test_empty_metrics_returns_zero(self):
        result = compute([])
        assert result.overall_score == 0.0
        assert result.contributions == {}


class TestContributions:
    def test_higher_weight_metric_contributes_more(self):
        # complexity weight (0.20) > cohesion weight (0.05)
        metrics = [
            make_metric("complexity", 100.0),
            make_metric("cohesion", 100.0),
        ]
        result = compute(metrics)
        assert result.contributions["complexity"] > result.contributions["cohesion"]

    def test_contributions_keys_match_metrics(self):
        metrics = [make_metric(name, 50.0) for name in ALL_METRICS]
        result = compute(metrics)
        assert set(result.contributions.keys()) == set(ALL_METRICS)
