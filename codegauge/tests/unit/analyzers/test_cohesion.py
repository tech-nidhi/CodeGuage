"""Unit tests for CohesionAnalyzer."""
from __future__ import annotations

import pytest

from engine.analyzers.cohesion import CohesionAnalyzer
from tests.conftest import parse_snippet


@pytest.fixture
def analyzer():
    return CohesionAnalyzer()


class TestMetricName:
    def test_metric_name(self, analyzer):
        assert analyzer.metric_name == "cohesion"


class TestReturnShape:
    def test_result_has_required_fields(self, analyzer, clean_ir):
        result = analyzer.analyze(clean_ir)
        assert "signals" in result.raw_values
        assert "total_functions" in result.raw_values
        assert "total_classes" in result.raw_values
        assert 0.0 <= result.score <= 100.0


class TestMainGuard:
    def test_main_guard_in_library_module_flagged(self, analyzer):
        code = (
            "def utility():\n"
            "    return 1\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    utility()\n"
        )
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        main_findings = [f for f in result.findings if f.type == "script_mixed_with_library"]
        assert len(main_findings) == 1

    def test_pure_library_module_not_flagged(self, analyzer, clean_ir):
        result = analyzer.analyze(clean_ir)
        main_findings = [f for f in result.findings if f.type == "script_mixed_with_library"]
        assert len(main_findings) == 0


class TestModuleSprawl:
    def test_many_top_level_variables_flagged(self, analyzer):
        # 20 module-level assignments
        lines = [f"VAR_{i} = {i}\n" for i in range(20)]
        code = "".join(lines)
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        sprawl = [f for f in result.findings if f.type == "module_variable_sprawl"]
        assert len(sprawl) == 1

    def test_few_top_level_variables_not_flagged(self, analyzer):
        code = "MAX_SIZE = 100\nMIN_SIZE = 1\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        sprawl = [f for f in result.findings if f.type == "module_variable_sprawl"]
        assert len(sprawl) == 0


class TestScoreRange:
    def test_score_always_in_valid_range(self, analyzer, clean_ir, messy_ir):
        for ir in (clean_ir, messy_ir):
            result = analyzer.analyze(ir)
            assert 0.0 <= result.score <= 100.0
