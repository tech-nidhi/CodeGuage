"""Unit tests for ComplexityAnalyzer."""
from __future__ import annotations

import pytest

from engine.analyzers.complexity import ComplexityAnalyzer
from tests.conftest import parse_snippet


@pytest.fixture
def analyzer():
    return ComplexityAnalyzer()


class TestComplexityAnalyzerMetricName:
    def test_metric_name(self, analyzer):
        assert analyzer.metric_name == "complexity"


class TestEmptyModule:
    def test_no_functions_returns_perfect_score(self, analyzer):
        ir = parse_snippet("x = 1\n")
        result = analyzer.analyze(ir)
        assert result.score == 100.0
        assert result.raw_values["functions_analyzed"] == 0
        assert result.findings == []


class TestSimpleFunction:
    def test_linear_function_scores_high(self, analyzer):
        code = "def add(a, b):\n    return a + b\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.score == 100.0
        assert result.raw_values["max_cyclomatic"] == 1

    def test_single_branch_stays_low_complexity(self, analyzer):
        code = (
            "def check(x):\n"
            "    if x > 0:\n"
            "        return True\n"
            "    return False\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.raw_values["max_cyclomatic"] == 2
        assert result.score == 100.0


class TestHighComplexity:
    def test_many_branches_reduces_score(self, analyzer, messy_ir):
        result = analyzer.analyze(messy_ir)
        assert result.score < 70.0

    def test_high_complexity_produces_findings(self, analyzer, messy_ir):
        result = analyzer.analyze(messy_ir)
        finding_types = [f.type for f in result.findings]
        assert "high_complexity" in finding_types

    def test_finding_includes_line_number(self, analyzer, messy_ir):
        result = analyzer.analyze(messy_ir)
        for finding in result.findings:
            assert finding.line is not None
            assert finding.line > 0


class TestBooleanOperators:
    def test_bool_op_adds_to_complexity(self, analyzer):
        code = (
            "def check(a, b, c):\n"
            "    if a and b and c:\n"
            "        return True\n"
            "    return False\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        # base(1) + if(1) + and with 3 values adds 2 → cc = 4
        assert result.raw_values["max_cyclomatic"] == 4


class TestRawValues:
    def test_raw_values_include_per_function(self, analyzer):
        code = (
            "def foo(x):\n"
            "    if x:\n"
            "        return 1\n"
            "    return 0\n"
            "\n"
            "def bar():\n"
            "    return 42\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.raw_values["functions_analyzed"] == 2
        assert "per_function" in result.raw_values
        names = [f["name"] for f in result.raw_values["per_function"]]
        assert "foo" in names
        assert "bar" in names
