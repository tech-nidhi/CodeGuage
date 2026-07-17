"""
Python AST parser — translates raw source code into the IntermediateRepresentation.

This is the ONLY file that touches the ast module directly.
Everything it produces goes through the IR contract defined in ir.py.
"""
from __future__ import annotations

import ast
import textwrap

from domain.errors import ParseError
from engine.ast_parser.ir import (
    ClassInfo,
    FunctionInfo,
    ImportInfo,
    IntermediateRepresentation,
    ParameterInfo,
)


def parse(source_code: str) -> IntermediateRepresentation:
    """
    Parse Python source code into an IntermediateRepresentation.

    Raises:
        ParseError: if the source code contains a syntax error.
    """
    # Normalize indentation (handles copy-pasted code with leading spaces)
    source_code = textwrap.dedent(source_code)

    try:
        tree = ast.parse(source_code, mode="exec")
    except SyntaxError as exc:
        raise ParseError(
            message=str(exc.msg) if exc.msg else "Syntax error in submitted code",
            line=exc.lineno,
            col=exc.offset,
        ) from exc

    source_lines = source_code.splitlines()
    logical_line_count = _count_logical_lines(source_lines)

    functions: list[FunctionInfo] = []
    classes: list[ClassInfo] = []
    imports: list[ImportInfo] = []
    all_names: list[tuple[str, int]] = []

    _walk_module(
        tree=tree,
        source_lines=source_lines,
        functions=functions,
        classes=classes,
        imports=imports,
        all_names=all_names,
    )

    return IntermediateRepresentation(
        source_code=source_code,
        source_lines=source_lines,
        tree=tree,
        functions=functions,
        classes=classes,
        imports=imports,
        all_names=all_names,
        logical_line_count=logical_line_count,
    )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _walk_module(
    tree: ast.Module,
    source_lines: list[str],
    functions: list[FunctionInfo],
    classes: list[ClassInfo],
    imports: list[ImportInfo],
    all_names: list[tuple[str, int]],
) -> None:
    """Walk the top-level AST and populate IR collections."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            func_info = _build_function_info(node, source_lines, is_method=False)
            functions.append(func_info)
            # Record parameter names
            for param in func_info.parameters:
                all_names.append((param.name, node.lineno))

        elif isinstance(node, ast.ClassDef):
            class_info = _build_class_info(node, source_lines)
            classes.append(class_info)
            all_names.append((node.name, node.lineno))
            # Add methods to the flat functions list too (for cross-cutting analysis)
            functions.extend(class_info.methods)

        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append(_build_import_info(node))

        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            all_names.append((node.id, node.lineno))

        elif isinstance(node, (ast.arg,)):
            # Function argument (already handled in _build_function_info,
            # but capture here for completeness in name traversal)
            pass


def _build_function_info(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    source_lines: list[str],
    is_method: bool,
) -> FunctionInfo:
    parameters = _extract_parameters(node.args)
    decorators = [_decorator_name(d) for d in node.decorator_list]
    return FunctionInfo(
        name=node.name,
        lineno=node.lineno,
        end_lineno=node.end_lineno or node.lineno,
        col_offset=node.col_offset,
        parameters=parameters,
        return_annotations=node.returns is not None,
        is_method=is_method,
        is_async=isinstance(node, ast.AsyncFunctionDef),
        decorators=decorators,
        node=node,
    )


def _build_class_info(node: ast.ClassDef, source_lines: list[str]) -> ClassInfo:
    base_names = [_name_from_expr(b) for b in node.bases]
    methods: list[FunctionInfo] = []
    for child in ast.walk(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.append(_build_function_info(child, source_lines, is_method=True))
    return ClassInfo(
        name=node.name,
        lineno=node.lineno,
        end_lineno=node.end_lineno or node.lineno,
        base_names=base_names,
        methods=methods,
        node=node,
    )


def _build_import_info(node: ast.Import | ast.ImportFrom) -> ImportInfo:
    if isinstance(node, ast.ImportFrom):
        return ImportInfo(
            module=node.module,
            names=[alias.name for alias in node.names],
            lineno=node.lineno,
            is_from_import=True,
        )
    return ImportInfo(
        module=None,
        names=[alias.name for alias in node.names],
        lineno=node.lineno,
        is_from_import=False,
    )


def _extract_parameters(args: ast.arguments) -> list[ParameterInfo]:
    """Extract all parameters from a function's argument spec."""
    params: list[ParameterInfo] = []

    all_args = args.posonlyargs + args.args + args.kwonlyargs
    if args.vararg:
        all_args.append(args.vararg)
    if args.kwarg:
        all_args.append(args.kwarg)

    # Defaults are right-aligned — compute offset
    n_defaults = len(args.defaults)
    n_pos = len(args.posonlyargs) + len(args.args)

    for i, arg in enumerate(args.posonlyargs + args.args):
        default_index = i - (n_pos - n_defaults)
        has_default = default_index >= 0
        params.append(
            ParameterInfo(
                name=arg.arg,
                has_default=has_default,
                has_type_annotation=arg.annotation is not None,
            )
        )

    for arg in args.kwonlyargs:
        params.append(
            ParameterInfo(
                name=arg.arg,
                has_default=True,  # kwonly args always have defaults (or kw_defaults)
                has_type_annotation=arg.annotation is not None,
            )
        )

    if args.vararg:
        params.append(
            ParameterInfo(
                name=f"*{args.vararg.arg}",
                has_default=False,
                has_type_annotation=args.vararg.annotation is not None,
            )
        )

    if args.kwarg:
        params.append(
            ParameterInfo(
                name=f"**{args.kwarg.arg}",
                has_default=False,
                has_type_annotation=args.kwarg.annotation is not None,
            )
        )

    return params


def _decorator_name(node: ast.expr) -> str:
    """Best-effort extraction of a decorator's name as a string."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_name_from_expr(node.value)}.{node.attr}"
    if isinstance(node, ast.Call):
        return _decorator_name(node.func)
    return "<decorator>"


def _name_from_expr(node: ast.expr) -> str:
    """Best-effort extraction of a dotted name from an expression node."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_name_from_expr(node.value)}.{node.attr}"
    return "<expr>"


def _count_logical_lines(source_lines: list[str]) -> int:
    """Count non-blank, non-comment lines."""
    count = 0
    for line in source_lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            count += 1
    return count


from engine.ast_parser.base import BaseParser

class PythonParser(BaseParser):
    """Python AST parser adapter."""

    def parse(self, source_code: str) -> IntermediateRepresentation:
        return parse(source_code)
