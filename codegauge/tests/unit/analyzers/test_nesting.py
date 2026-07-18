"""Unit tests for NestingAnalyzer."""
from __future__ import annotations

import pytest

from engine.analyzers.nesting import NestingAnalyzer
from tests.conftest import parse_snippet


@pytest.fixture
def analyzer():
    return NestingAnalyzer()


class TestMetricName:
    def test_metric_name(self, analyzer):
        assert analyzer.metric_name == "nesting"


class TestFlatCode:
    def test_no_nesting_scores_perfect(self, analyzer):
        code = "def fn(x):\n    return x + 1\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.score == 100.0
        assert result.raw_values["file_max_depth"] == 0

    def test_single_if_no_violation(self, analyzer):
        code = (
            "def fn(x):\n"
            "    if x > 0:\n"
            "        return x\n"
            "    return 0\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.raw_values["deep_block_count"] == 0
        assert result.score == 100.0


class TestDeepNesting:
    def test_four_levels_deep_produces_finding(self, analyzer):
        code = (
            "def fn(x):\n"
            "    if x:\n"
            "        for i in x:\n"
            "            while i:\n"
            "                if i > 0:\n"
            "                    pass\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        deep_findings = [f for f in result.findings if f.type == "deep_nesting"]
        assert len(deep_findings) >= 1

    def test_deep_nesting_reduces_score(self, analyzer, messy_ir):
        result = analyzer.analyze(messy_ir)
        assert result.score < 100.0

    def test_finding_references_function_name(self, analyzer):
        code = (
            "def deeply_nested(x):\n"
            "    if x:\n"
            "        for i in x:\n"
            "            while i:\n"
            "                if i > 0:\n"
            "                    pass\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        symbols = [f.symbol for f in result.findings]
        assert "deeply_nested" in symbols


class TestRawValues:
    def test_raw_values_present(self, analyzer, clean_ir):
        result = analyzer.analyze(clean_ir)
        assert "file_max_depth" in result.raw_values
        assert "threshold" in result.raw_values
        assert "deep_block_count" in result.raw_values
        assert "per_function" in result.raw_values
