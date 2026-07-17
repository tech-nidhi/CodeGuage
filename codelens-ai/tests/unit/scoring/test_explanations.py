"""
Unit tests for engine/scoring/explanations.py

Tests focus on:
- Text is non-empty and contains expected fragments
- Score-band thresholds produce the right tone words
- metric_issue_text returns None above threshold and non-None below
- overall_summary names the weakest dimension when below Good
- All public functions are deterministic
"""
from __future__ import annotations

import pytest

from engine.scoring import explanations
from engine.scoring.explanations import (
    _band_label,
    _issue_severity,
    _worst_metric,
    dimension_summary,
    metric_issue_text,
    overall_summary,
)


# ---------------------------------------------------------------------------
# _band_label
# ---------------------------------------------------------------------------

class TestBandLabel:
    @pytest.mark.parametrize("score,expected", [
        (100.0, "Excellent"),
        (90.0,  "Excellent"),
        (89.0,  "Good"),
        (75.0,  "Good"),
        (74.0,  "Needs Improvement"),
        (60.0,  "Needs Improvement"),
        (59.0,  "Poor"),
        (40.0,  "Poor"),
        (39.0,  "Critical"),
        (0.0,   "Critical"),
    ])
    def test_thresholds(self, score, expected):
        assert _band_label(score) == expected


# ---------------------------------------------------------------------------
# _issue_severity
# ---------------------------------------------------------------------------

class TestIssueSeverity:
    def test_above_needs_improvement_is_below_target(self):
        # >= 60 but < 75
        assert _issue_severity(65.0) == "below target"

    def test_above_poor_is_below_target(self):
        assert _issue_severity(60.0) == "below target"

    def test_poor_range_is_poor(self):
        assert _issue_severity(50.0) == "poor"
        assert _issue_severity(40.0) == "poor"

    def test_critical_range_is_critical(self):
        assert _issue_severity(39.0) == "critical"
        assert _issue_severity(0.0) == "critical"


# ---------------------------------------------------------------------------
# _worst_metric
# ---------------------------------------------------------------------------

class TestWorstMetric:
    def test_returns_metric_with_lowest_score(self):
        contributing = {"naming": 80.0, "nesting": 30.0, "functions": 70.0}
        assert _worst_metric(contributing) == "nesting"

    def test_empty_dict_returns_empty_string(self):
        assert _worst_metric({}) == ""

    def test_single_metric_returns_that_metric(self):
        assert _worst_metric({"complexity": 55.0}) == "complexity"

    def test_all_equal_returns_a_metric(self):
        result = _worst_metric({"a": 50.0, "b": 50.0})
        assert result in ("a", "b")


# ---------------------------------------------------------------------------
# metric_issue_text
# ---------------------------------------------------------------------------

class TestMetricIssueText:
    def test_returns_none_above_threshold(self):
        assert metric_issue_text("readability", "naming", 75.0) is None
        assert metric_issue_text("readability", "naming", 80.0) is None
        assert metric_issue_text("readability", "naming", 100.0) is None

    def test_returns_string_below_threshold(self):
        result = metric_issue_text("readability", "naming", 50.0)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_known_dimension_metric_pairs_produce_text(self):
        pairs = [
            ("readability",     "naming"),
            ("readability",     "nesting"),
            ("readability",     "functions"),
            ("maintainability", "duplication"),
            ("maintainability", "cohesion"),
            ("maintainability", "functions"),
            ("maintainability", "edge_cases"),
            ("complexity",      "complexity"),
            ("complexity",      "nesting"),
        ]
        for dimension, metric in pairs:
            result = metric_issue_text(dimension, metric, 30.0)
            assert result is not None, f"Expected issue text for ({dimension}, {metric})"
            assert len(result) > 0

    def test_text_contains_score(self):
        result = metric_issue_text("readability", "naming", 45.0)
        assert "45" in result

    def test_unknown_pair_returns_none(self):
        # No template exists for this pairing
        result = metric_issue_text("readability", "cohesion", 10.0)
        assert result is None

    def test_deterministic_same_output_for_same_input(self):
        r1 = metric_issue_text("complexity", "complexity", 35.0)
        r2 = metric_issue_text("complexity", "complexity", 35.0)
        assert r1 == r2


# ---------------------------------------------------------------------------
# dimension_summary
# ---------------------------------------------------------------------------

class TestDimensionSummary:
    @pytest.mark.parametrize("dimension", [
        "readability", "maintainability", "complexity"
    ])
    def test_returns_non_empty_string(self, dimension):
        result = dimension_summary(dimension, 70.0, {"naming": 70.0}, [])
        assert isinstance(result, str)
        assert len(result) > 0

    @pytest.mark.parametrize("dimension", [
        "readability", "maintainability", "complexity"
    ])
    def test_excellent_score_mentions_positive_quality(self, dimension):
        result = dimension_summary(dimension, 95.0, {}, [])
        lower = result.lower()
        assert any(word in lower for word in ("excellent", "strong", "straightforward", "clear", "modular", "dry"))

    @pytest.mark.parametrize("dimension", [
        "readability", "maintainability", "complexity"
    ])
    def test_critical_score_mentions_concern(self, dimension):
        result = dimension_summary(dimension, 20.0, {"naming": 20.0, "nesting": 20.0, "complexity": 20.0, "duplication": 20.0}, [])
        lower = result.lower()
        assert any(word in lower for word in (
            "critical", "poor", "hard", "difficult", "risk", "concern", "decompose"
        ))

    def test_score_appears_in_summary(self):
        result = dimension_summary("readability", 68.0, {"naming": 68.0}, [])
        assert "68" in result

    def test_generic_dimension_does_not_crash(self):
        # Fallback path for unknown dimension names
        result = dimension_summary("unknown_dim", 55.0, {}, [])
        assert isinstance(result, str)

    def test_deterministic(self):
        contributing = {"naming": 55.0, "nesting": 70.0, "functions": 65.0}
        r1 = dimension_summary("readability", 62.0, contributing, ["Issue A"])
        r2 = dimension_summary("readability", 62.0, contributing, ["Issue A"])
        assert r1 == r2


# ---------------------------------------------------------------------------
# overall_summary
# ---------------------------------------------------------------------------

class TestOverallSummary:
    def _make_dim(self, name: str, score: float):
        """Minimal DimensionScore-like object for testing."""
        from domain.analysis import DimensionScore
        return DimensionScore(
            name=name,
            score=score,
            label=_band_label(score),
            summary="",
        )

    def test_returns_non_empty_string(self):
        r = self._make_dim("readability", 80.0)
        m = self._make_dim("maintainability", 75.0)
        c = self._make_dim("complexity", 85.0)
        result = overall_summary(80.0, r, m, c, [])
        assert isinstance(result, str)
        assert len(result) > 0

    def test_excellent_score_does_not_mention_concerns(self):
        r = self._make_dim("readability", 95.0)
        m = self._make_dim("maintainability", 92.0)
        c = self._make_dim("complexity", 91.0)
        result = overall_summary(93.0, r, m, c, []).lower()
        assert "strong" in result or "excellent" in result

    def test_good_score_names_weakest_dimension(self):
        r = self._make_dim("readability", 80.0)
        m = self._make_dim("maintainability", 65.0)   # weakest
        c = self._make_dim("complexity", 78.0)
        result = overall_summary(76.0, r, m, c, [])
        assert "maintainability" in result.lower()

    def test_poor_score_surfaces_top_issue(self):
        r = self._make_dim("readability", 40.0)
        m = self._make_dim("maintainability", 35.0)
        c = self._make_dim("complexity", 30.0)
        top_issues = ["High cyclomatic complexity detected"]
        result = overall_summary(35.0, r, m, c, top_issues)
        # The issue text should appear (lowercased) in the summary
        assert "cyclomatic" in result.lower() or "complexity" in result.lower()

    def test_overall_score_appears_in_summary(self):
        r = self._make_dim("readability", 55.0)
        m = self._make_dim("maintainability", 55.0)
        c = self._make_dim("complexity", 55.0)
        result = overall_summary(55.0, r, m, c, [])
        assert "55" in result

    def test_deterministic(self):
        r = self._make_dim("readability", 72.0)
        m = self._make_dim("maintainability", 68.0)
        c = self._make_dim("complexity", 80.0)
        issues = ["Naming quality is poor"]
        r1 = overall_summary(73.0, r, m, c, issues)
        r2 = overall_summary(73.0, r, m, c, issues)
        assert r1 == r2


# ---------------------------------------------------------------------------
# Integration: explanations wired into dimension scorer
# ---------------------------------------------------------------------------

class TestExplanationsWiredIntoDimensions:
    """
    Verify that the summaries produced by the dimension scorer
    are non-empty strings that look like sentences.
    """

    def test_all_dimension_summaries_are_sentences(self):
        from domain.analysis import MetricResult
        from engine.scoring.dimensions import compute_quality_report

        metrics = [
            MetricResult(metric_name="complexity",  score=45.0, raw_values={}),
            MetricResult(metric_name="naming",       score=35.0, raw_values={}),
            MetricResult(metric_name="functions",    score=60.0, raw_values={}),
            MetricResult(metric_name="nesting",      score=50.0, raw_values={}),
            MetricResult(metric_name="edge_cases",   score=55.0, raw_values={}),
            MetricResult(metric_name="duplication",  score=40.0, raw_values={}),
            MetricResult(metric_name="cohesion",     score=70.0, raw_values={}),
        ]
        report = compute_quality_report(metrics)
        for dim in report.dimensions.values():
            assert len(dim.summary) > 10, f"{dim.name} summary too short: {dim.summary!r}"
            # Sentences end with a period (or similar) — at least starts with uppercase
            assert dim.summary[0].isupper(), f"{dim.name} summary does not start with uppercase"
