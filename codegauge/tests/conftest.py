"""
Shared pytest fixtures available to all tests.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from engine.ast_parser.ir import IntermediateRepresentation
from engine.ast_parser import parser as ast_parser

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "python_samples"


def load_fixture(name: str) -> str:
    """Read a fixture Python file and return its source as a string."""
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


@pytest.fixture
def clean_source() -> str:
    return load_fixture("clean.py")


@pytest.fixture
def messy_source() -> str:
    return load_fixture("complex_nested.py")


@pytest.fixture
def syntax_error_source() -> str:
    return load_fixture("syntax_error.py")


@pytest.fixture
def clean_ir(clean_source: str) -> IntermediateRepresentation:
    return ast_parser.parse(clean_source)


@pytest.fixture
def messy_ir(messy_source: str) -> IntermediateRepresentation:
    return ast_parser.parse(messy_source)


# ---------------------------------------------------------------------------
# Inline code helpers — for concise single-function test cases
# ---------------------------------------------------------------------------

def parse_snippet(code: str) -> IntermediateRepresentation:
    """Parse a short inline code string into an IR for use in tests."""
    return ast_parser.parse(code)
