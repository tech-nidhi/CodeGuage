from __future__ import annotations

import pytest

from domain.errors import ParseError, LanguageNotSupportedError
from domain.submission import Language
from engine.ast_parser.ir import IntermediateRepresentation
from engine.ast_parser.java_parser import JavaParser
from engine.analyzers.complexity import ComplexityAnalyzer
from engine.analyzers.nesting import NestingAnalyzer
from engine.analyzers.naming import NamingAnalyzer
from engine.analyzers.duplication import DuplicationAnalyzer
from engine.analyzers.cohesion import CohesionAnalyzer
from engine.router import route_and_analyze


def test_java_parser_clean():
    parser = JavaParser()
    code = """
    import java.util.List;
    import java.io.*;

    public class Calculator extends BaseCalculator implements Comparable<Calculator> {
        public static int add(int a, int b) {
            if (a > 0) {
                return a + b;
            }
            for (int i = 0; i < 10; i++) {
                b++;
            }
            return b;
        }
    }
    """
    ir = parser.parse(code)
    
    # Check IR basic counts
    assert ir.total_classes == 1
    assert ir.total_functions == 1
    assert len(ir.imports) == 2
    assert ir.logical_line_count > 5

    # Check Class details
    cls = ir.classes[0]
    assert cls.name == "Calculator"
    assert "BaseCalculator" in cls.base_names
    assert "Comparable<Calculator>" in cls.base_names
    assert len(cls.methods) == 1

    # Check Function details
    func = ir.functions[0]
    assert func.name == "add"
    assert func.is_method is True
    assert len(func.parameters) == 2
    assert func.parameters[0].name == "a"
    assert func.parameters[0].has_type_annotation is True

    # Check names list (names like Calculator, add, a, b should be indexed)
    names = [n[0] for n in ir.all_names]
    assert "Calculator" in names
    assert "add" in names
    assert "a" in names
    assert "b" in names


def test_java_parser_syntax_error():
    parser = JavaParser()
    # Missing closing brace
    bad_code = """public class A {
        void test() {
            if (x > 0) {
                return;
            
        }
    }"""
    with pytest.raises(ParseError) as exc_info:
        parser.parse(bad_code)
    assert exc_info.value.line > 0


def test_analyzer_compatibility():
    parser = JavaParser()
    code = """
    public class DataModel {
        public int evaluate(int value) {
            int tempVal = 10;
            if (value > 100) {
                for (int i = 0; i < 5; i++) {
                    if (value % 2 == 0) {
                        tempVal += i;
                    }
                }
            }
            return tempVal;
        }
    }
    """
    ir = parser.parse(code)

    # Verify all shared analyzers run cleanly on the mapped Java IR
    comp_res = ComplexityAnalyzer().analyze(ir)
    assert comp_res.score > 0
    assert len(comp_res.findings) >= 0

    nest_res = NestingAnalyzer().analyze(ir)
    assert nest_res.score > 0
    
    naming_res = NamingAnalyzer().analyze(ir)
    assert naming_res.score >= 0

    dup_res = DuplicationAnalyzer().analyze(ir)
    assert dup_res.score > 0

    coh_res = CohesionAnalyzer().analyze(ir)
    assert coh_res.score > 0


def test_language_routing():
    # Verify valid python routing runs successfully
    res_py = route_and_analyze(Language.PYTHON, "test-py-id", "x = 1\n")
    assert res_py.submission_id == "test-py-id"

    # Verify unsupported routing raises LanguageNotSupportedError
    with pytest.raises(LanguageNotSupportedError):
        route_and_analyze(Language.CPP, "test-cpp-id", "int main() {}\n")
