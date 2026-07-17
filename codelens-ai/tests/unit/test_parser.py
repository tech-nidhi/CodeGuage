"""Unit tests for the AST parser and IntermediateRepresentation."""
from __future__ import annotations

import pytest

from domain.errors import ParseError
from engine.ast_parser import parser as ast_parser
from tests.conftest import parse_snippet


class TestParseSuccess:
    def test_clean_code_parses_without_error(self, clean_source):
        ir = ast_parser.parse(clean_source)
        assert ir is not None

    def test_ir_contains_functions(self, clean_ir):
        assert len(clean_ir.functions) > 0

    def test_ir_contains_classes(self, clean_ir):
        assert len(clean_ir.classes) > 0

    def test_function_info_has_correct_name(self, clean_ir):
        names = clean_ir.all_function_names
        assert "calculate_discount" in names

    def test_function_info_has_line_numbers(self, clean_ir):
        for func in clean_ir.functions:
            assert func.lineno > 0
            assert func.end_lineno >= func.lineno

    def test_function_line_count_correct(self, clean_ir):
        for func in clean_ir.functions:
            assert func.line_count >= 1

    def test_class_info_populated(self, clean_ir):
        class_names = clean_ir.all_class_names
        assert "PricingEngine" in class_names

    def test_imports_populated(self):
        code = "import os\nfrom pathlib import Path\n"
        ir = parse_snippet(code)
        assert len(ir.imports) == 2

    def test_logical_line_count_excludes_blanks_and_comments(self):
        code = "# comment\n\ndef fn():\n    return 1\n"
        ir = parse_snippet(code)
        assert ir.logical_line_count == 2  # def + return

    def test_source_lines_split_correctly(self, clean_ir):
        assert len(clean_ir.source_lines) > 0
        assert isinstance(clean_ir.source_lines[0], str)


class TestParseFailure:
    def test_syntax_error_raises_parse_error(self, syntax_error_source):
        with pytest.raises(ParseError) as exc_info:
            ast_parser.parse(syntax_error_source)
        assert exc_info.value.line is not None

    def test_parse_error_has_message(self, syntax_error_source):
        with pytest.raises(ParseError) as exc_info:
            ast_parser.parse(syntax_error_source)
        assert len(exc_info.value.message) > 0

    def test_empty_string_parses_successfully(self):
        ir = ast_parser.parse("")
        assert ir.total_functions == 0
        assert ir.logical_line_count == 0


class TestParameterParsing:
    def test_parameters_extracted(self, clean_ir):
        # calculate_discount has 2 params: price, discount_rate
        fn = next(f for f in clean_ir.functions if f.name == "calculate_discount")
        param_names = [p.name for p in fn.parameters]
        assert "price" in param_names
        assert "discount_rate" in param_names

    def test_param_count_excludes_self(self):
        code = "class Foo:\n    def method(self, a, b):\n        pass\n"
        ir = parse_snippet(code)
        method = next(f for f in ir.functions if f.name == "method")
        assert method.param_count == 2  # excludes self

    def test_type_annotated_param_detected(self):
        code = "def fn(x: int, y: str) -> bool:\n    return True\n"
        ir = parse_snippet(code)
        fn = ir.functions[0]
        assert all(p.has_type_annotation for p in fn.parameters)
        assert fn.return_annotations is True

    def test_unannotated_param_detected(self):
        code = "def fn(x, y):\n    pass\n"
        ir = parse_snippet(code)
        fn = ir.functions[0]
        assert all(not p.has_type_annotation for p in fn.parameters)


class TestDeduplication:
    def test_dedent_normalizes_leading_indentation(self):
        code = "    def fn():\n        return 1\n"
        ir = ast_parser.parse(code)
        assert len(ir.functions) == 1
