"""Unit tests for FunctionAnalyzer."""
from __future__ import annotations

import pytest

from engine.analyzers.functions import FunctionAnalyzer
from tests.conftest import parse_snippet


@pytest.fixture
def analyzer():
    return FunctionAnalyzer()


class TestMetricName:
    def test_metric_name(self, analyzer):
        assert analyzer.metric_name == "functions"


class TestEmptyModule:
    def test_no_functions_returns_perfect_score(self, analyzer):
        ir = parse_snippet("x = 1\n")
        result = analyzer.analyze(ir)
        assert result.score == 100.0
        assert result.raw_values["total_functions"] == 0


class TestFunctionLength:
    def test_short_function_no_penalty(self, analyzer):
        code = "def short():\n    return 1\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        long_findings = [f for f in result.findings if f.type == "long_function"]
        assert len(long_findings) == 0

    def test_long_function_flagged(self, analyzer):
        # Build a 35-line function body
        lines = ["def long_func():\n"]
        for i in range(35):
            lines.append(f"    x_{i} = {i}\n")
        lines.append("    return x_0\n")
        code = "".join(lines)
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        long_findings = [f for f in result.findings if f.type == "long_function"]
        assert len(long_findings) == 1
        assert result.score < 100.0


class TestParameterCount:
    def test_few_params_no_penalty(self, analyzer):
        code = "def fn(a, b, c):\n    return a + b + c\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        param_findings = [f for f in result.findings if f.type == "too_many_parameters"]
        assert len(param_findings) == 0

    def test_many_params_flagged(self, analyzer):
        code = "def fn(a, b, c, d, e, f, g):\n    return a\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        param_findings = [f for f in result.findings if f.type == "too_many_parameters"]
        assert len(param_findings) == 1

    def test_self_excluded_from_count(self, analyzer):
        code = "class Foo:\n    def method(self, a, b, c, d, e):\n        pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        # 'self' excluded → 5 params, at the limit (MAX_PARAMETERS=5), no finding
        param_findings = [f for f in result.findings if f.type == "too_many_parameters"]
        assert len(param_findings) == 0


class TestMissingDocstring:
    def test_public_function_without_docstring_flagged(self, analyzer):
        code = "def public_function():\n    return 1\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        doc_findings = [f for f in result.findings if f.type == "missing_docstring"]
        assert len(doc_findings) == 1

    def test_private_function_without_docstring_not_flagged(self, analyzer):
        code = "def _private():\n    return 1\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        doc_findings = [f for f in result.findings if f.type == "missing_docstring"]
        assert len(doc_findings) == 0

    def test_function_with_docstring_not_flagged(self, analyzer):
        code = 'def documented():\n    """Does something."""\n    return 1\n'
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        doc_findings = [f for f in result.findings if f.type == "missing_docstring"]
        assert len(doc_findings) == 0


class TestCleanCodeScoresHigh:
    def test_clean_fixture_scores_above_threshold(self, analyzer, clean_ir):
        result = analyzer.analyze(clean_ir)
        assert result.score >= 60.0
