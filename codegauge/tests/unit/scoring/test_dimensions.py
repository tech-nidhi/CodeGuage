"""
Unit tests for engine/scoring/dimensions.py

Tests are organised around the public contract:
  compute_quality_report(metric_results) → QualityReport

Every assertion is on the shape, range, or determinism of the output —
never on the exact wording of generated text (that belongs in test_explanations.py).
"""
from __future__ import annotations

import pytest

from domain.analysis import MetricResult, QualityReport
from engine.scoring.dimensions import (
    _band_label,
    _score_dimension,
    compute_quality_report,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ALL_METRICS = [
    "complexity", "naming", "functions", "nesting",
    "edge_cases", "duplication", "cohesion",
]


def make_metrics(score: float, names: list[str] | None = None) -> list[MetricResult]:
    """Return a list of MetricResults all set to the same score."""
    names = names or ALL_METRICS
    return [MetricResult(metric_name=n, score=score, raw_values={}) for n in names]


def make_metric_map(**kwargs: float) -> list[MetricResult]:
    """Return MetricResults with individually specified scores."""
    return [MetricResult(metric_name=k, score=v, raw_values={}) for k, v in kwargs.items()]


# ---------------------------------------------------------------------------
# compute_quality_report — output shape
# ---------------------------------------------------------------------------

class TestQualityReportShape:
    def test_returns_quality_report(self):
        report = compute_quality_report(make_metrics(80.0))
        assert isinstance(report, QualityReport)

    def test_contains_all_four_dimensions(self):
        report = compute_quality_report(make_metrics(80.0))
        assert "readability" in report.dimensions
        assert "maintainability" in report.dimensions
        assert "complexity" in report.dimensions
        assert "overall_quality" in report.dimensions

    def test_property_accessors_work(self):
        report = compute_quality_report(make_metrics(80.0))
        assert report.readability is not None
        assert report.maintainability is not None
        assert report.complexity is not None
        assert report.overall_quality is not None

    def test_each_dimension_has_required_fields(self):
        report = compute_quality_report(make_metrics(70.0))
        for dim in report.dimensions.values():
            assert dim.name != ""
            assert dim.label != ""
            assert dim.summary != ""
            assert isinstance(dim.contributing_metrics, dict)
            assert isinstance(dim.metric_weights, dict)
            assert isinstance(dim.top_issues, list)

    def test_dimension_names_match_keys(self):
        report = compute_quality_report(make_metrics(80.0))
        for key, dim in report.dimensions.items():
            assert dim.name == key


# ---------------------------------------------------------------------------
# Score ranges
# ---------------------------------------------------------------------------

class TestScoreRanges:
    def test_all_perfect_scores_produce_100(self):
        report = compute_quality_report(make_metrics(100.0))
        for dim in report.dimensions.values():
            assert dim.score == pytest.approx(100.0, abs=0.01), (
                f"{dim.name} expected 100, got {dim.score}"
            )

    def test_all_zero_scores_produce_zero(self):
        report = compute_quality_report(make_metrics(0.0))
        for dim in report.dimensions.values():
            assert dim.score == pytest.approx(0.0, abs=0.01), (
                f"{dim.name} expected 0, got {dim.score}"
            )

    def test_all_scores_within_0_100(self):
        import random
        random.seed(99)
        for _ in range(20):
            scores = {m: random.uniform(0, 100) for m in ALL_METRICS}
            report = compute_quality_report(make_metric_map(**scores))
            for dim in report.dimensions.values():
                assert 0.0 <= dim.score <= 100.0, (
                    f"{dim.name} score {dim.score} out of range"
                )

    def test_score_is_rounded_to_two_decimal_places(self):
        report = compute_quality_report(make_metrics(33.333333))
        for dim in report.dimensions.values():
            # Verify no more than 2 decimal places
            assert round(dim.score, 2) == dim.score


# ---------------------------------------------------------------------------
# Dimension composition — readability
# ---------------------------------------------------------------------------

class TestReadabilityDimension:
    def test_naming_drives_readability(self):
        """Naming has the highest weight (0.50) — low naming with zero nesting/functions
        must still score lower than high naming with zero nesting/functions."""
        # 0.5*10 + 0.3*0 + 0.2*0 = 5.0
        low_naming  = _score_dimension("readability", {"naming": 10.0,  "nesting": 0.0,   "functions": 0.0})
        # 0.5*100 + 0.3*0 + 0.2*0 = 50.0
        high_naming = _score_dimension("readability", {"naming": 100.0, "nesting": 0.0,   "functions": 0.0})
        assert low_naming.score < high_naming.score

    def test_readability_uses_only_its_metrics(self):
        report = compute_quality_report(make_metrics(80.0))
        contributors = set(report.readability.contributing_metrics.keys())
        assert contributors == {"naming", "nesting", "functions"}

    def test_readability_weights_sum_to_one(self):
        report = compute_quality_report(make_metrics(70.0))
        total = sum(report.readability.metric_weights.values())
        assert total == pytest.approx(1.0, abs=1e-6)


# ---------------------------------------------------------------------------
# Dimension composition — maintainability
# ---------------------------------------------------------------------------

class TestMaintainabilityDimension:
    def test_duplication_drives_maintainability(self):
        """Duplication has the highest weight (0.30). Isolate by zeroing all others."""
        low_dup  = _score_dimension("maintainability", {"duplication": 10.0,  "cohesion": 0.0, "functions": 0.0, "edge_cases": 0.0})
        high_dup = _score_dimension("maintainability", {"duplication": 100.0, "cohesion": 0.0, "functions": 0.0, "edge_cases": 0.0})
        assert low_dup.score < high_dup.score

    def test_maintainability_uses_only_its_metrics(self):
        report = compute_quality_report(make_metrics(80.0))
        contributors = set(report.maintainability.contributing_metrics.keys())
        assert contributors == {"duplication", "cohesion", "functions", "edge_cases"}

    def test_maintainability_weights_sum_to_one(self):
        report = compute_quality_report(make_metrics(70.0))
        total = sum(report.maintainability.metric_weights.values())
        assert total == pytest.approx(1.0, abs=1e-6)


# ---------------------------------------------------------------------------
# Dimension composition — complexity
# ---------------------------------------------------------------------------

class TestComplexityDimension:
    def test_complexity_metric_drives_complexity_dimension(self):
        """complexity metric has weight 0.65 — isolate by zeroing nesting."""
        low_cc  = _score_dimension("complexity", {"complexity": 10.0,  "nesting": 0.0})
        high_cc = _score_dimension("complexity", {"complexity": 100.0, "nesting": 0.0})
        assert low_cc.score < high_cc.score

    def test_complexity_uses_only_its_metrics(self):
        report = compute_quality_report(make_metrics(80.0))
        contributors = set(report.complexity.contributing_metrics.keys())
        assert contributors == {"complexity", "nesting"}

    def test_complexity_weights_sum_to_one(self):
        report = compute_quality_report(make_metrics(70.0))
        total = sum(report.complexity.metric_weights.values())
        assert total == pytest.approx(1.0, abs=1e-6)


# ---------------------------------------------------------------------------
# Overall quality dimension
# ---------------------------------------------------------------------------

class TestOverallQualityDimension:
    def test_overall_uses_three_dimension_scores(self):
        report = compute_quality_report(make_metrics(80.0))
        contributors = set(report.overall_quality.contributing_metrics.keys())
        assert contributors == {"readability", "maintainability", "complexity"}

    def test_overall_weights_sum_to_one(self):
        report = compute_quality_report(make_metrics(70.0))
        total = sum(report.overall_quality.metric_weights.values())
        assert total == pytest.approx(1.0, abs=1e-6)

    def test_overall_score_between_dimension_min_and_max(self):
        """Overall score must lie between the lowest and highest dimension scores."""
        report = compute_quality_report(make_metrics(60.0))
        dim_scores = [
            report.readability.score,
            report.maintainability.score,
            report.complexity.score,
        ]
        assert min(dim_scores) <= report.overall_quality.score <= max(dim_scores) + 0.01

    def test_overall_score_higher_than_all_dims_when_all_perfect(self):
        report = compute_quality_report(make_metrics(100.0))
        assert report.overall_quality.score == pytest.approx(100.0, abs=0.01)

    def test_overall_lower_than_all_dims_when_all_zero(self):
        report = compute_quality_report(make_metrics(0.0))
        assert report.overall_quality.score == pytest.approx(0.0, abs=0.01)


# ---------------------------------------------------------------------------
# Missing metrics — weight redistribution
# ---------------------------------------------------------------------------

class TestMissingMetrics:
    def test_missing_metric_does_not_zero_dimension(self):
        """Removing one metric should not collapse the dimension to 0."""
        # Readability uses naming(0.5), nesting(0.3), functions(0.2)
        # Remove functions — remaining weight should redistribute
        metrics_no_functions = make_metric_map(naming=80.0, nesting=80.0)
        report = compute_quality_report(metrics_no_functions)
        assert report.readability.score > 0.0

    def test_missing_metric_redistributes_weight_to_100(self):
        """With only one metric, it gets full weight → score equals that metric."""
        only_naming = make_metric_map(naming=70.0)
        report = compute_quality_report(only_naming)
        # Only naming contributes, so readability score == naming score
        assert report.readability.score == pytest.approx(70.0, abs=0.01)
        assert sum(report.readability.metric_weights.values()) == pytest.approx(1.0, abs=1e-6)

    def test_no_metrics_at_all_produces_zero_score(self):
        report = compute_quality_report([])
        for dim in report.dimensions.values():
            assert dim.score == 0.0

    def test_no_metrics_produces_non_empty_summary(self):
        report = compute_quality_report([])
        for dim in report.dimensions.values():
            assert len(dim.summary) > 0


# ---------------------------------------------------------------------------
# Labels
# ---------------------------------------------------------------------------

class TestBandLabels:
    @pytest.mark.parametrize("score,expected_label", [
        (100.0, "Excellent"),
        (90.0,  "Excellent"),
        (89.9,  "Good"),
        (75.0,  "Good"),
        (74.9,  "Needs Improvement"),
        (60.0,  "Needs Improvement"),
        (59.9,  "Poor"),
        (40.0,  "Poor"),
        (39.9,  "Critical"),
        (0.0,   "Critical"),
    ])
    def test_band_label_thresholds(self, score, expected_label):
        assert _band_label(score) == expected_label

    def test_label_populated_on_dimension_score(self):
        report = compute_quality_report(make_metrics(95.0))
        assert report.readability.label == "Excellent"

    def test_low_score_gets_critical_label(self):
        report = compute_quality_report(make_metrics(10.0))
        assert report.readability.label == "Critical"


# ---------------------------------------------------------------------------
# Top issues
# ---------------------------------------------------------------------------

class TestTopIssues:
    def test_top_issues_empty_when_score_excellent(self):
        report = compute_quality_report(make_metrics(100.0))
        # Scores of 100 are above the Good threshold → no issues
        assert report.readability.top_issues == []
        assert report.maintainability.top_issues == []
        assert report.complexity.top_issues == []

    def test_top_issues_populated_for_low_score(self):
        report = compute_quality_report(make_metrics(20.0))
        # At least one dimension should have top_issues
        has_issues = any(
            len(dim.top_issues) > 0
            for key, dim in report.dimensions.items()
            if key != "overall_quality"
        )
        assert has_issues

    def test_top_issues_max_three(self):
        report = compute_quality_report(make_metrics(10.0))
        for dim in report.dimensions.values():
            assert len(dim.top_issues) <= 3

    def test_top_issues_are_non_empty_strings(self):
        report = compute_quality_report(make_metrics(30.0))
        for dim in report.dimensions.values():
            for issue in dim.top_issues:
                assert isinstance(issue, str)
                assert len(issue) > 0


# ---------------------------------------------------------------------------
# Determinism
# ---------------------------------------------------------------------------

class TestDeterminism:
    def test_same_input_produces_identical_output(self):
        metrics = make_metrics(67.5)
        r1 = compute_quality_report(metrics)
        r2 = compute_quality_report(metrics)
        for key in r1.dimensions:
            assert r1.dimensions[key].score == r2.dimensions[key].score
            assert r1.dimensions[key].summary == r2.dimensions[key].summary
            assert r1.dimensions[key].top_issues == r2.dimensions[key].top_issues

    def test_pipeline_integration_has_quality_report(self, clean_source):
        from engine.pipeline import run
        result = run("det-qr-test", clean_source)
        assert result.quality_report is not None
        assert result.quality_report.overall_quality is not None

    def test_clean_code_scores_higher_than_messy(self, clean_source, messy_source):
        from engine.pipeline import run
        clean = run("clean-qr", clean_source)
        messy = run("messy-qr", messy_source)
        assert clean.quality_report.overall_quality.score > messy.quality_report.overall_quality.score


# ---------------------------------------------------------------------------
# Serialisation round-trip (to_dict / rehydration)
# ---------------------------------------------------------------------------

class TestSerialisationRoundTrip:
    def test_to_dict_produces_dict(self):
        report = compute_quality_report(make_metrics(70.0))
        d = report.to_dict()
        assert isinstance(d, dict)
        assert "readability" in d
        assert "overall_quality" in d

    def test_dimension_to_dict_has_all_keys(self):
        report = compute_quality_report(make_metrics(70.0))
        d = report.to_dict()
        for dim_dict in d.values():
            for key in ("name", "score", "label", "summary",
                        "contributing_metrics", "metric_weights", "top_issues"):
                assert key in dim_dict, f"Missing key '{key}' in dimension dict"

    def test_dict_scores_match_domain_scores(self):
        report = compute_quality_report(make_metrics(55.0))
        d = report.to_dict()
        for key, dim in report.dimensions.items():
            assert d[key]["score"] == round(dim.score, 2)

    def test_rehydration_roundtrip(self):
        """Simulate the DB save → load cycle via _dict_to_quality_report."""
        from repository.results_repo import _dict_to_quality_report
        report = compute_quality_report(make_metrics(72.0))
        serialised = report.to_dict()
        restored = _dict_to_quality_report(serialised)

        for key in report.dimensions:
            original = report.dimensions[key]
            rehydrated = restored.dimensions[key]
            assert rehydrated.name == original.name
            assert rehydrated.score == pytest.approx(original.score, abs=0.01)
            assert rehydrated.label == original.label
            assert rehydrated.summary == original.summary
            assert rehydrated.top_issues == original.top_issues
