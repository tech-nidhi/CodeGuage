"""Unit tests for NamingAnalyzer."""
from __future__ import annotations

import pytest

from engine.analyzers.naming import NamingAnalyzer
from tests.conftest import parse_snippet


@pytest.fixture
def analyzer():
    return NamingAnalyzer()


class TestMetricName:
    def test_metric_name(self, analyzer):
        assert analyzer.metric_name == "naming"


class TestCleanCode:
    def test_well_named_code_scores_high(self, analyzer, clean_ir):
        result = analyzer.analyze(clean_ir)
        assert result.score >= 70.0

    def test_no_generic_name_findings_in_clean_code(self, analyzer, clean_ir):
        result = analyzer.analyze(clean_ir)
        # INFO-level generic findings (e.g. loop var 'item') are acceptable
        # but there should be no WARNING or ERROR level generic name violations
        from domain.analysis import Severity
        high_severity_generic = [
            f for f in result.findings
            if "generic" in f.type and f.severity in (Severity.WARNING, Severity.ERROR)
        ]
        assert len(high_severity_generic) == 0


class TestSingleCharNames:
    def test_single_char_variable_flagged(self, analyzer):
        code = "def foo():\n    a = 1\n    return a\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        types = [f.type for f in result.findings]
        assert "single_char_variable" in types

    def test_acceptable_loop_var_not_flagged(self, analyzer):
        code = "def foo(items):\n    for i in items:\n        print(i)\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        single_char = [f for f in result.findings if f.type == "single_char_variable" and f.symbol == "i"]
        assert len(single_char) == 0


class TestNonSnakeCase:
    def test_camel_case_function_flagged(self, analyzer):
        code = "def myFunction():\n    pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        types = [f.type for f in result.findings]
        assert "non_snake_case_function" in types

    def test_snake_case_function_not_flagged(self, analyzer):
        code = "def my_function():\n    pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        snake_violations = [f for f in result.findings if f.type == "non_snake_case_function"]
        assert len(snake_violations) == 0


class TestNonPascalClass:
    def test_snake_case_class_flagged(self, analyzer):
        code = "class my_class:\n    pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        types = [f.type for f in result.findings]
        assert "non_pascal_case_class" in types

    def test_pascal_case_class_not_flagged(self, analyzer):
        code = "class MyClass:\n    pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        pascal_violations = [f for f in result.findings if f.type == "non_pascal_case_class"]
        assert len(pascal_violations) == 0


class TestGenericNames:
    def test_generic_function_name_flagged(self, analyzer):
        code = "def data():\n    pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        types = [f.type for f in result.findings]
        assert "generic_function_name" in types

    def test_descriptive_function_name_not_flagged(self, analyzer):
        code = "def calculate_total_price():\n    pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        generic = [f for f in result.findings if f.type == "generic_function_name"]
        assert len(generic) == 0


class TestDunderExemption:
    def test_dunder_method_not_flagged(self, analyzer):
        code = "class Foo:\n    def __init__(self):\n        pass\n"
        ir = parse_snippet(code)
        result = analyzer.analyze(ir)
        # __init__ should not produce non_snake_case or generic findings
        init_findings = [f for f in result.findings if f.symbol == "__init__"]
        assert len(init_findings) == 0


class TestScoreDecreasesWithViolations:
    def test_messy_naming_scores_lower(self, analyzer, messy_ir):
        result = analyzer.analyze(messy_ir)
        assert result.score < 60.0
