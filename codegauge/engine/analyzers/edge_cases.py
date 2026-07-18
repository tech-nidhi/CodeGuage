"""
EdgeCaseAnalyzer — measures how well the code handles boundary conditions.

Signals of good edge-case awareness:
- None/null checks before dereferencing
- Empty collection checks (len(x) == 0, not x, if x:)
- Exception handling (try/except blocks)
- Index bound awareness (try/except IndexError, explicit len() checks)
- Type checks when accepting broad input

We do not require all of these everywhere — we look for their presence
relative to the code's complexity and the number of functions.
"""
from __future__ import annotations

import ast

from domain.analysis import Finding, MetricResult, Severity
from engine.analyzers.base import BaseAnalyzer
from engine.ast_parser.ir import FunctionInfo, IntermediateRepresentation


class EdgeCaseAnalyzer(BaseAnalyzer):
    metric_name = "edge_cases"

    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        findings: list[Finding] = []

        none_check_count = 0
        empty_check_count = 0
        exception_handling_count = 0
        bare_except_count = 0
        swallowed_except_count = 0
        functions_without_guards = 0

        for func in ir.functions:
            if func.node is None:
                continue

            func_metrics = _analyze_function(func)

            none_check_count += func_metrics["none_checks"]
            empty_check_count += func_metrics["empty_checks"]
            exception_handling_count += func_metrics["try_blocks"]
            bare_except_count += func_metrics["bare_excepts"]
            swallowed_except_count += func_metrics["swallowed_excepts"]

            if func_metrics["bare_excepts"] > 0:
                findings.append(Finding(
                    type="bare_except",
                    severity=Severity.ERROR,
                    message=(
                        f"Function '{func.name}' uses a bare 'except:' clause. "
                        f"Always catch specific exception types."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

            if func_metrics["swallowed_excepts"] > 0:
                findings.append(Finding(
                    type="swallowed_exception",
                    severity=Severity.WARNING,
                    message=(
                        f"Function '{func.name}' has an except block with no handler body (pass/ellipsis). "
                        f"Silently swallowing exceptions hides bugs."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

            # Functions with parameters but no guards at all are a weak signal
            if func.param_count > 0 and func_metrics["none_checks"] == 0 and func_metrics["empty_checks"] == 0:
                functions_without_guards += 1
                findings.append(Finding(
                    type="no_input_guards",
                    severity=Severity.INFO,
                    message=(
                        f"Function '{func.name}' accepts {func.param_count} parameter(s) "
                        f"but has no None or empty-collection checks. "
                        f"Consider validating inputs at the boundary."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

        # Scoring: penalties for bad patterns, bonus for good ones
        total_functions = max(len(ir.functions), 1)
        penalty = (
            bare_except_count * 20.0
            + swallowed_except_count * 10.0
            + (functions_without_guards / total_functions) * 30.0
        )
        bonus = min(20.0, (none_check_count + empty_check_count) * 2.0)
        score = self.clamp(70.0 + bonus - penalty)

        return MetricResult(
            metric_name=self.metric_name,
            score=score,
            raw_values={
                "none_checks": none_check_count,
                "empty_checks": empty_check_count,
                "exception_handling_count": exception_handling_count,
                "bare_except_count": bare_except_count,
                "swallowed_except_count": swallowed_except_count,
                "functions_without_guards": functions_without_guards,
                "total_functions": len(ir.functions),
            },
            findings=findings,
        )


def _analyze_function(func: FunctionInfo) -> dict:
    """Count edge-case handling patterns within a single function."""
    none_checks = 0
    empty_checks = 0
    try_blocks = 0
    bare_excepts = 0
    swallowed_excepts = 0

    for node in ast.walk(func.node):
        # None comparison: `if x is None`, `if x is not None`
        if isinstance(node, ast.Compare):
            for comparator in node.comparators:
                if isinstance(comparator, ast.Constant) and comparator.value is None:
                    none_checks += 1

        # Empty checks: `if not x`, `if len(x) == 0`, truthiness check
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            empty_checks += 1

        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "len":
                empty_checks += 1

        # Try blocks
        elif isinstance(node, ast.Try):
            try_blocks += 1

        # Exception handlers
        elif isinstance(node, ast.ExceptHandler):
            if node.type is None:
                bare_excepts += 1
            # Swallowed: body is only Pass or Ellipsis
            if _is_empty_handler(node):
                swallowed_excepts += 1

    return {
        "none_checks": none_checks,
        "empty_checks": empty_checks,
        "try_blocks": try_blocks,
        "bare_excepts": bare_excepts,
        "swallowed_excepts": swallowed_excepts,
    }


def _is_empty_handler(handler: ast.ExceptHandler) -> bool:
    """Return True if the except handler body does nothing meaningful."""
    for stmt in handler.body:
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            # `...` (Ellipsis) or bare string
            continue
        return False
    return True
