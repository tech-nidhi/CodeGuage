"""
Intermediate Representation (IR) — the normalized view of a parsed Python file.

Analyzers interact ONLY with this IR, never with ast.AST directly.
If we ever swap the parsing backend (e.g., to tree-sitter), only parser.py changes.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass, field


@dataclass
class ParameterInfo:
    name: str
    has_default: bool
    has_type_annotation: bool


@dataclass
class FunctionInfo:
    """Represents a single function or method definition."""

    name: str
    lineno: int               # 1-indexed start line
    end_lineno: int           # 1-indexed end line
    col_offset: int
    parameters: list[ParameterInfo] = field(default_factory=list)
    return_annotations: bool = False
    is_method: bool = False   # True if defined inside a class
    is_async: bool = False
    decorators: list[str] = field(default_factory=list)
    node: ast.FunctionDef | ast.AsyncFunctionDef | None = field(default=None, repr=False)

    @property
    def line_count(self) -> int:
        return max(1, self.end_lineno - self.lineno + 1)

    @property
    def param_count(self) -> int:
        # Exclude 'self' and 'cls' from count
        return sum(1 for p in self.parameters if p.name not in ("self", "cls"))


@dataclass
class ClassInfo:
    """Represents a single class definition."""

    name: str
    lineno: int
    end_lineno: int
    base_names: list[str] = field(default_factory=list)
    methods: list[FunctionInfo] = field(default_factory=list)
    node: ast.ClassDef | None = field(default=None, repr=False)

    @property
    def method_count(self) -> int:
        return len(self.methods)


@dataclass
class ImportInfo:
    """Represents a single import statement."""

    module: str | None        # None for bare 'import x'
    names: list[str]
    lineno: int
    is_from_import: bool


@dataclass
class IntermediateRepresentation:
    """
    The normalized, queryable representation of a parsed Python source file.
    All analyzers receive an instance of this class and nothing else from the parser.
    """

    source_code: str
    source_lines: list[str]          # source_code split by newline, 0-indexed
    tree: ast.Module                 # raw AST — available for advanced traversal

    functions: list[FunctionInfo] = field(default_factory=list)
    classes: list[ClassInfo] = field(default_factory=list)
    imports: list[ImportInfo] = field(default_factory=list)

    # Flat list of ALL names defined at any scope (variables, params, loop vars, etc.)
    all_names: list[tuple[str, int]] = field(default_factory=list)  # (name, lineno)

    # Total non-blank, non-comment source lines
    logical_line_count: int = 0

    @property
    def total_functions(self) -> int:
        return len(self.functions)

    @property
    def total_classes(self) -> int:
        return len(self.classes)

    @property
    def all_function_names(self) -> list[str]:
        return [f.name for f in self.functions]

    @property
    def all_class_names(self) -> list[str]:
        return [c.name for c in self.classes]

    def get_source_lines(self, start: int, end: int) -> list[str]:
        """Return source lines [start, end] inclusive, 1-indexed."""
        return self.source_lines[start - 1 : end]
