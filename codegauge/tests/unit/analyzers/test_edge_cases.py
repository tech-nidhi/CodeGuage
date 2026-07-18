"""Unit tests for EdgeCaseAnalyzer."""
from __future__ import annotations

import pytest

from engine.analyzers.edge_cases import EdgeCaseAnalyzer
from tests.conftest import parse_snippet


@pytest.fixture
def analyzer():
    return EdgeCaseAnalyzer()


class TestMetricName:
    def test_metric_name(self, analyzer):
        assert analyzer.metric_name == "edge_cases"


class TestBareExcept:
    def test_bare_except_flagged(self, analyzer):
        code = (
            "def fn():\n"
            "    try:\n"
            "        pass\n"
            "    except:\n"
            "        pass\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        types = [f.type for f in result.findings]
        assert "bare_except" in types

    def test_specific_except_not_flagged(self, analyzer):
        code = (
            "def fn():\n"
            "    try:\n"
            "        pass\n"
            "    except ValueError:\n"
            "        pass\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        bare = [f for f in result.findings if f.type == "bare_except"]
        assert len(bare) == 0


class TestSwallowedException:
    def test_pass_in_except_flagged(self, analyzer):
        code = (
            "def fn():\n"
            "    try:\n"
            "        risky()\n"
            "    except ValueError:\n"
            "        pass\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        swallowed = [f for f in result.findings if f.type == "swallowed_exception"]
        assert len(swallowed) == 1

    def test_except_with_handler_not_flagged(self, analyzer):
        code = (
            "def fn():\n"
            "    try:\n"
            "        risky()\n"
            "    except ValueError as exc:\n"
            "        log(exc)\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        swallowed = [f for f in result.findings if f.type == "swallowed_exception"]
        assert len(swallowed) == 0


class TestNoneChecks:
    def test_none_check_counted(self, analyzer):
        code = (
            "def fn(x):\n"
            "    if x is None:\n"
            "        return 0\n"
            "    return x\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        assert result.raw_values["none_checks"] >= 1


class TestNoInputGuards:
    def test_function_with_params_but_no_guards_flagged(self, analyzer):
        code = "def fn(user_id):\n    return user_id * 2\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        no_guard = [f for f in result.findings if f.type == "no_input_guards"]
        assert len(no_guard) == 1

    def test_function_with_none_check_not_flagged(self, analyzer):
        code = (
            "def fn(user_id):\n"
            "    if user_id is None:\n"
            "        return None\n"
            "    return user_id * 2\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        no_guard = [f for f in result.findings if f.type == "no_input_guards"]
        assert len(no_guard) == 0


class TestBareExceptLowersScore:
    def test_messy_code_scores_lower(self, analyzer, messy_ir):
        result = analyzer.analyze(messy_ir)
        assert result.score < 80.0
