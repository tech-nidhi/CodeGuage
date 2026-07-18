"""Unit tests for DuplicationAnalyzer."""
from __future__ import annotations

import pytest

from engine.analyzers.duplication import DuplicationAnalyzer
from tests.conftest import parse_snippet


@pytest.fixture
def analyzer():
    return DuplicationAnalyzer()


class TestMetricName:
    def test_metric_name(self, analyzer):
        assert analyzer.metric_name == "duplication"


class TestSingleFunction:
    def test_single_function_scores_perfect(self, analyzer):
        code = "def fn(x):\n    return x + 1\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.score == 100.0
        assert result.raw_values["clone_pairs"] == 0


class TestIdenticalFunctions:
    def test_identical_functions_flagged(self, analyzer, messy_ir):
        # messy fixture has functions p() and q() which are structural clones
        result = analyzer.analyze(messy_ir)
        assert result.raw_values["clone_pairs"] >= 1
        clone_findings = [f for f in result.findings if f.type == "structural_clone"]
        assert len(clone_findings) >= 1

    def test_clone_finding_has_both_function_names(self, analyzer, messy_ir):
        result = analyzer.analyze(messy_ir)
        clone_findings = [f for f in result.findings if f.type == "structural_clone"]
        assert len(clone_findings) >= 1
        # At least one finding should mention both p and q
        found = any("p" in f.message and "q" in f.message for f in clone_findings)
        assert found


class TestDistinctFunctions:
    def test_different_functions_not_cloned(self, analyzer):
        code = (
            "def add(a, b):\n"
            "    return a + b\n"
            "\n"
            "def greet(name):\n"
            "    print(f'Hello {name}')\n"
            "    return name\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.raw_values["clone_pairs"] == 0

    def test_distinct_short_functions_score_higher_than_clones(self, analyzer):
        code = (
            "def add(a, b):\n"
            "    return a + b\n"
            "\n"
            "def greet(name):\n"
            "    print(f'Hello {name}')\n"
            "    return name\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.raw_values["clone_pairs"] == 0
        assert result.score == 100.0


class TestRawValues:
    def test_raw_values_include_functions_analyzed(self, analyzer, clean_ir):
        result = analyzer.analyze(clean_ir)
        assert "functions_analyzed" in result.raw_values
        assert result.raw_values["functions_analyzed"] >= 0
