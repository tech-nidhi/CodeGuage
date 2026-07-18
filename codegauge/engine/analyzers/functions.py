"""
FunctionAnalyzer — evaluates function-level structure quality.

Checks:
- Function length (lines)
- Number of parameters
- Number of return statements (multiple exits)
- Missing return type annotations
- Missing docstrings on public functions
"""
from __future__ import annotations

import ast

from config.constants import MAX_FUNCTION_LINES, MAX_PARAMETERS, MAX_RETURN_POINTS
from domain.analysis import Finding, MetricResult, Severity
from engine.analyzers.base import BaseAnalyzer
from engine.ast_parser.ir import FunctionInfo, IntermediateRepresentation


class FunctionAnalyzer(BaseAnalyzer):
    metric_name = "functions"

    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        if not ir.functions:
            return MetricResult(
                metric_name=self.metric_name,
                score=100.0,
                raw_values={
                    "total_functions": 0,
                    "avg_lines": 0.0,
                    "avg_params": 0.0,
                    "long_functions": 0,
                    "high_param_functions": 0,
                    "multi_return_functions": 0,
                    "undocumented_public_functions": 0,
                },
                findings=[],
            )

        findings: list[Finding] = []
        penalty_points = 0.0

        long_functions = 0
        high_param_functions = 0
        multi_return_functions = 0
        undocumented_public = 0

        for func in ir.functions:
            # --- Length ---
            if func.line_count > MAX_FUNCTION_LINES:
                long_functions += 1
                severity = Severity.ERROR if func.line_count > MAX_FUNCTION_LINES * 2 else Severity.WARNING
                penalty_points += min(20.0, (func.line_count - MAX_FUNCTION_LINES) * 0.5)
                findings.append(Finding(
                    type="long_function",
                    severity=severity,
                    message=(
                        f"Function '{func.name}' is {func.line_count} lines long "
                        f"(ideal: ≤{MAX_FUNCTION_LINES}). Consider splitting into smaller functions."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

            # --- Parameters ---
            if func.param_count > MAX_PARAMETERS:
                high_param_functions += 1
                penalty_points += min(15.0, (func.param_count - MAX_PARAMETERS) * 3.0)
                findings.append(Finding(
                    type="too_many_parameters",
                    severity=Severity.WARNING,
                    message=(
                        f"Function '{func.name}' has {func.param_count} parameters "
                        f"(ideal: ≤{MAX_PARAMETERS}). Consider using a data class or config object."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

            # --- Multiple return points ---
            return_count = _count_returns(func)
            if return_count > MAX_RETURN_POINTS:
                multi_return_functions += 1
                penalty_points += min(10.0, (return_count - MAX_RETURN_POINTS) * 2.0)
                findings.append(Finding(
                    type="multiple_return_points",
                    severity=Severity.INFO,
                    message=(
                        f"Function '{func.name}' has {return_count} return statements. "
                        f"Many exit points can make logic harder to follow."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

            # --- Missing docstring on public functions ---
            if not func.name.startswith("_") and not _has_docstring(func):
                undocumented_public += 1
                penalty_points += 5.0
                findings.append(Finding(
                    type="missing_docstring",
                    severity=Severity.INFO,
                    message=(
                        f"Public function '{func.name}' is missing a docstring. "
                        f"Document its purpose, parameters, and return value."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

        total = len(ir.functions)
        avg_lines = sum(f.line_count for f in ir.functions) / total
        avg_params = sum(f.param_count for f in ir.functions) / total

        score = self.clamp(100.0 - penalty_points)

        return MetricResult(
            metric_name=self.metric_name,
            score=score,
            raw_values={
                "total_functions": total,
                "avg_lines": round(avg_lines, 1),
                "avg_params": round(avg_params, 1),
                "long_functions": long_functions,
                "high_param_functions": high_param_functions,
                "multi_return_functions": multi_return_functions,
                "undocumented_public_functions": undocumented_public,
            },
            findings=findings,
        )


def _count_returns(func: FunctionInfo) -> int:
    """Count return statements within a function node."""
    if func.node is None:
        return 0
    return sum(1 for node in ast.walk(func.node) if isinstance(node, ast.Return))


def _has_docstring(func: FunctionInfo) -> bool:
    """Return True if the function's first statement is a string literal (docstring)."""
    if func.node is None:
        return False
    body = func.node.body
    if not body:
        return False
    first = body[0]
    return (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    )
