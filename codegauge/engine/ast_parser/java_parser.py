from __future__ import annotations

import ast
import logging
from typing import Any

import tree_sitter_java as tsjava
from tree_sitter import Language, Parser

from domain.errors import ParseError
from engine.ast_parser.base import BaseParser
from engine.ast_parser.ir import (
    ClassInfo,
    FunctionInfo,
    ImportInfo,
    IntermediateRepresentation,
    ParameterInfo,
)

logger = logging.getLogger(__name__)


class JavaParser(BaseParser):
    """Java AST parser adapter using Tree-sitter."""

    def __init__(self) -> None:
        # Initialize the Tree-sitter Java parser
        self.language = Language(tsjava.language())
        self.parser = Parser(self.language)

    def parse(self, source_code: str) -> IntermediateRepresentation:
        """
        Parse Java source code into IntermediateRepresentation.
        Raises ParseError if a syntax error is found in the code.
        """
        source_bytes = source_code.encode("utf-8")
        tree = self.parser.parse(source_bytes)
        root = tree.root_node

        # Check for syntax errors using the deepest error finder
        if root.has_error:
            err_node = self._find_deepest_error_node(root)
            line_no = (err_node.start_point[0] + 1) if err_node else 1
            raise ParseError(
                message="Java syntax error: invalid or incomplete statement.",
                line=line_no,
            )

        source_lines = source_code.splitlines()
        logical_line_count = self._count_logical_lines(source_lines)

        # 1. Collect all functions and classes
        functions: list[FunctionInfo] = []
        classes: list[ClassInfo] = []
        imports: list[ImportInfo] = []
        all_names: list[tuple[str, int]] = []

        self._traverse_tree(
            node=root,
            source_bytes=source_bytes,
            functions=functions,
            classes=classes,
            imports=imports,
        )

        # Collect all identifier names
        self._collect_all_identifiers(root, source_bytes, all_names)

        # 2. Build the mapped Python AST representation for shared analyzers
        py_ast_body = self._to_python_ast(root, source_bytes)
        if not isinstance(py_ast_body, list):
            py_ast_body = [py_ast_body] if py_ast_body else []

        py_module = ast.Module(body=py_ast_body, type_ignores=[])

        return IntermediateRepresentation(
            source_code=source_code,
            source_lines=source_lines,
            tree=py_module,
            functions=functions,
            classes=classes,
            imports=imports,
            all_names=all_names,
            logical_line_count=logical_line_count,
        )

    def _find_deepest_error_node(self, node: Any) -> Any | None:
        """Find the deepest child node that has an error flag set."""
        if not node.has_error:
            return None
        for child in node.children:
            if child.has_error:
                res = self._find_deepest_error_node(child)
                if res:
                    return res
        return node

    def _count_logical_lines(self, source_lines: list[str]) -> int:
        """Count non-blank, non-comment lines in Java."""
        count = 0
        in_block_comment = False
        for line in source_lines:
            stripped = line.strip()
            if not stripped:
                continue
            
            # Handle block comment boundaries
            if in_block_comment:
                if "*/" in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith("/*"):
                if "*/" not in stripped:
                    in_block_comment = True
                continue

            if stripped.startswith("//") or stripped.startswith("*"):
                continue

            count += 1
        return count

    def _traverse_tree(
        self,
        node: Any,
        source_bytes: bytes,
        functions: list[FunctionInfo],
        classes: list[ClassInfo],
        imports: list[ImportInfo],
    ) -> None:
        """Walk tree-sitter node recursively to build high-level IR infos."""
        node_type = node.type
        start_row = node.start_point[0] + 1
        end_row = node.end_point[0] + 1
        col_offset = node.start_point[1]

        if node_type == "import_declaration":
            # Extract import details (e.g. import java.util.List; or import java.util.*;)
            stmt = node.text.decode("utf-8").strip()
            # Remove trailing semicolon
            if stmt.endswith(";"):
                stmt = stmt[:-1]
            # Remove "import " prefix
            if stmt.startswith("import "):
                stmt = stmt[len("import "):]
            
            parts = stmt.split(".")
            if parts:
                if parts[-1] == "*":
                    module = ".".join(parts[:-1])
                    names = ["*"]
                else:
                    module = ".".join(parts[:-1]) if len(parts) > 1 else None
                    names = [parts[-1]]
                imports.append(
                    ImportInfo(
                        module=module,
                        names=names,
                        lineno=start_row,
                        is_from_import=True,
                    )
                )

        elif node_type == "class_declaration":
            name_node = node.child_by_field_name("name")
            class_name = name_node.text.decode("utf-8") if name_node else "UnknownClass"

            # Check for base classes/interfaces
            base_names: list[str] = []
            superclass_node = node.child_by_field_name("superclass")
            if superclass_node:
                txt = superclass_node.text.decode("utf-8").strip()
                if txt.startswith("extends "):
                    txt = txt[len("extends "):].strip()
                base_names.append(txt)
            interfaces_node = node.child_by_field_name("interfaces")
            if interfaces_node:
                for interface in interfaces_node.named_children:
                    txt = interface.text.decode("utf-8").strip()
                    if txt.startswith("implements "):
                        txt = txt[len("implements "):].strip()
                    base_names.append(txt)

            # Build class element representation (without methods yet)
            class_info = ClassInfo(
                name=class_name,
                lineno=start_row,
                end_lineno=end_row,
                base_names=base_names,
                methods=[],
                node=self._to_python_ast(node, source_bytes),
            )
            classes.append(class_info)

        elif node_type == "method_declaration":
            name_node = node.child_by_field_name("name")
            method_name = name_node.text.decode("utf-8") if name_node else "unknownMethod"

            # Parse parameters
            params: list[ParameterInfo] = []
            params_node = node.child_by_field_name("parameters")
            if params_node:
                for param in params_node.named_children:
                    if param.type == "formal_parameter":
                        p_name_node = param.child_by_field_name("name")
                        p_name = p_name_node.text.decode("utf-8") if p_name_node else "arg"
                        params.append(
                            ParameterInfo(
                                name=p_name,
                                has_default=False,
                                has_type_annotation=True,
                            )
                        )

            # Build method info representation
            func_info = FunctionInfo(
                name=method_name,
                lineno=start_row,
                end_lineno=end_row,
                col_offset=col_offset,
                parameters=params,
                return_annotations=True,
                is_method=True,
                node=self._to_python_ast(node, source_bytes),
            )
            functions.append(func_info)

            # Map the method to its parent class if it lies within the class line bounds
            for cls in classes:
                if cls.lineno <= start_row <= cls.end_lineno:
                    cls.methods.append(func_info)

        # Traverse children
        for child in node.named_children:
            self._traverse_tree(child, source_bytes, functions, classes, imports)

    def _collect_all_identifiers(
        self, node: Any, source_bytes: bytes, names_list: list[tuple[str, int]]
    ) -> None:
        """Gathers all identifiers recursively in the tree."""
        if node.type == "identifier":
            name = node.text.decode("utf-8")
            line = node.start_point[0] + 1
            names_list.append((name, line))
        for child in node.children:
            self._collect_all_identifiers(child, source_bytes, names_list)

    def _to_python_ast(self, ts_node: Any, source_bytes: bytes) -> Any:
        """Translate tree-sitter Java AST node into standard Python ast objects."""
        node_type = ts_node.type
        start_row = ts_node.start_point[0] + 1
        start_col = ts_node.start_point[1]

        def process_body(nodes: list[Any]) -> list[ast.AST]:
            body_list = []
            for child in nodes:
                res = self._to_python_ast(child, source_bytes)
                if isinstance(res, list):
                    body_list.extend(res)
                elif res is not None:
                    body_list.append(res)
            if not body_list:
                body_list = [ast.Pass(lineno=start_row, col_offset=start_col)]
            return body_list

        if node_type == "class_declaration":
            name_node = ts_node.child_by_field_name("name")
            class_name = name_node.text.decode("utf-8") if name_node else "UnknownClass"
            body_node = ts_node.child_by_field_name("body")
            body_children = body_node.named_children if body_node else []

            py_class = ast.ClassDef(
                name=class_name,
                bases=[],
                keywords=[],
                decorator_list=[],
                body=process_body(body_children),
                lineno=start_row,
                col_offset=start_col,
            )
            return py_class

        elif node_type == "method_declaration":
            name_node = ts_node.child_by_field_name("name")
            method_name = name_node.text.decode("utf-8") if name_node else "unknownMethod"
            body_node = ts_node.child_by_field_name("body")
            body_children = body_node.named_children if body_node else []

            py_func = ast.FunctionDef(
                name=method_name,
                args=ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[]),
                decorator_list=[],
                body=process_body(body_children),
                lineno=start_row,
                col_offset=start_col,
            )
            return py_func

        elif node_type == "if_statement":
            con_node = ts_node.child_by_field_name("condition")
            py_con = self._to_python_ast(con_node, source_bytes) if con_node else None
            if not py_con or isinstance(py_con, list):
                py_con = ast.Constant(value=True, lineno=start_row, col_offset=start_col)

            consequent = ts_node.child_by_field_name("consequent")
            py_body = []
            if consequent:
                res = self._to_python_ast(consequent, source_bytes)
                py_body = res if isinstance(res, list) else [res] if res else []
            if not py_body:
                py_body = [ast.Pass(lineno=start_row, col_offset=start_col)]

            alternative = ts_node.child_by_field_name("alternative")
            py_orelse = []
            if alternative:
                res = self._to_python_ast(alternative, source_bytes)
                py_orelse = res if isinstance(res, list) else [res] if res else []

            return ast.If(
                test=py_con,
                body=py_body,
                orelse=py_orelse,
                lineno=start_row,
                col_offset=start_col,
            )

        elif node_type in ("for_statement", "enhanced_for_statement"):
            body_node = ts_node.child_by_field_name("body")
            py_body = []
            if body_node:
                res = self._to_python_ast(body_node, source_bytes)
                py_body = res if isinstance(res, list) else [res] if res else []
            if not py_body:
                py_body = [ast.Pass(lineno=start_row, col_offset=start_col)]

            return ast.For(
                target=ast.Name(id="_", ctx=ast.Store(), lineno=start_row, col_offset=start_col),
                iter=ast.Constant(value=None, lineno=start_row, col_offset=start_col),
                body=py_body,
                orelse=[],
                lineno=start_row,
                col_offset=start_col,
            )

        elif node_type in ("while_statement", "do_statement"):
            body_node = ts_node.child_by_field_name("body")
            py_body = []
            if body_node:
                res = self._to_python_ast(body_node, source_bytes)
                py_body = res if isinstance(res, list) else [res] if res else []
            if not py_body:
                py_body = [ast.Pass(lineno=start_row, col_offset=start_col)]

            return ast.While(
                test=ast.Constant(value=True, lineno=start_row, col_offset=start_col),
                body=py_body,
                orelse=[],
                lineno=start_row,
                col_offset=start_col,
            )

        elif node_type == "try_statement":
            body_node = ts_node.child_by_field_name("body")
            py_body = []
            if body_node:
                res = self._to_python_ast(body_node, source_bytes)
                py_body = res if isinstance(res, list) else [res] if res else []
            if not py_body:
                py_body = [ast.Pass(lineno=start_row, col_offset=start_col)]

            handlers = []
            for child in ts_node.named_children:
                if child.type == "catch_clause":
                    catch_body = child.child_by_field_name("body")
                    py_catch_body = []
                    if catch_body:
                        res = self._to_python_ast(catch_body, source_bytes)
                        py_catch_body = res if isinstance(res, list) else [res] if res else []
                    if not py_catch_body:
                        py_catch_body = [ast.Pass(lineno=start_row, col_offset=start_col)]

                    handlers.append(
                        ast.ExceptHandler(
                            type=None,
                            name=None,
                            body=py_catch_body,
                            lineno=child.start_point[0] + 1,
                            col_offset=child.start_point[1],
                        )
                    )

            py_final = []
            finally_node = None
            for child in ts_node.named_children:
                if child.type == "finally_clause":
                    finally_node = child
                    break
            if finally_node:
                res = self._to_python_ast(finally_node, source_bytes)
                py_final = res if isinstance(res, list) else [res] if res else []

            return ast.Try(
                body=py_body,
                handlers=handlers,
                orelse=[],
                finalbody=py_final,
                lineno=start_row,
                col_offset=start_col,
            )

        elif node_type == "block":
            return process_body(ts_node.named_children)

        elif node_type == "identifier":
            return ast.Name(
                id=ts_node.text.decode("utf-8"),
                ctx=ast.Load(),
                lineno=start_row,
                col_offset=start_col,
            )

        elif node_type in ("decimal_integer_literal", "string_literal", "null_literal", "boolean_literal"):
            return ast.Constant(
                value=ts_node.text.decode("utf-8"),
                lineno=start_row,
                col_offset=start_col,
            )

        else:
            results = []
            for child in ts_node.named_children:
                res = self._to_python_ast(child, source_bytes)
                if isinstance(res, list):
                    results.extend(res)
                elif res is not None:
                    results.append(res)
            return results
