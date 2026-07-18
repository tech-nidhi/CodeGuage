"""
ComplexityAnalyzer — measures cyclomatic complexity per function.

Cyclomatic complexity = number of linearly independent paths through a function.
Approximated as: 1 + number of branching nodes (if, elif, for, while, except,
with, assert, comprehension conditions, boolean operators).
"""
from __future__ import annotations

import ast

from config.constants import (
    COMPLEXITY_HIGH,
    COMPLEXITY_LOW,
    COMPLEXITY_MEDIUM,
)
from domain.analysis import Finding, MetricResult, Severity
from engine.analyzers.base import BaseAnalyzer
from engine.ast_parser.ir import FunctionInfo, IntermediateRepresentation

# AST node types that each add one to the complexity count
_BRANCHING_NODES = (
    ast.If,
    ast.For,
    ast.While,
    ast.ExceptHandler,
    ast.With,
    ast.AsyncWith,
    ast.AsyncFor,
    ast.Assert,
    ast.comprehension,
)


class ComplexityAnalyzer(BaseAnalyzer):
    metric_name = "complexity"

    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        if not ir.functions:
            return MetricResult(
                metric_name=self.metric_name,
                score=100.0,
                raw_values={"functions_analyzed": 0, "max_cyclomatic": 0, "avg_cyclomatic": 0.0},
                findings=[],
            )

        per_function: list[dict] = []
        findings: list[Finding] = []

        for func in ir.functions:
            cc = _cyclomatic_complexity(func)
            per_function.append({"name": func.name, "line": func.lineno, "complexity": cc})

            if cc > COMPLEXITY_LOW:
                severity = (
                    Severity.ERROR if cc > COMPLEXITY_HIGH
                    else Severity.WARNING if cc > COMPLEXITY_MEDIUM
                    else Severity.INFO
                )
                findings.append(
                    Finding(
                        type="high_complexity",
                        severity=severity,
                        message=(
                            f"Function '{func.name}' has cyclomatic complexity of {cc}. "
                            f"{'Consider decomposing into smaller functions.' if cc > COMPLEXITY_MEDIUM else 'Slightly above ideal threshold.'}"
                        ),
                        line=func.lineno,
                        symbol=func.name,
                    )
                )

        complexities = [f["complexity"] for f in per_function]
        max_cc = max(complexities)
        avg_cc = sum(complexities) / len(complexities)

        score = _score_from_max(max_cc)

        return MetricResult(
            metric_name=self.metric_name,
            score=self.clamp(score),
            raw_values={
                "functions_analyzed": len(per_function),
                "max_cyclomatic": max_cc,
                "avg_cyclomatic": round(avg_cc, 2),
                "per_function": per_function,
            },
            findings=findings,
        )


def _cyclomatic_complexity(func: FunctionInfo) -> int:
    """
    Compute cyclomatic complexity for a single function node.
    CC = 1 + count of branching nodes.
    Boolean operators (and/or) each add 1 per operator.
    """
    if func.node is None:
        return 1

    cc = 1  # base path
    for node in ast.walk(func.node):
        if isinstance(node, _BRANCHING_NODES):
            cc += 1
        elif isinstance(node, ast.BoolOp):
            # 'and'/'or' with N values creates N-1 additional paths
            cc += len(node.values) - 1
    return cc


def _score_from_max(max_cc: int) -> float:
    """Map max cyclomatic complexity to a 0–100 score."""
    if max_cc <= COMPLEXITY_LOW:
        return 100.0
    if max_cc <= COMPLEXITY_MEDIUM:
        return BaseAnalyzer.linear_penalty(max_cc, COMPLEXITY_LOW, COMPLEXITY_MEDIUM) * 0.30 + 70.0
    if max_cc <= COMPLEXITY_HIGH:
        return BaseAnalyzer.linear_penalty(max_cc, COMPLEXITY_MEDIUM, COMPLEXITY_HIGH) * 0.30 + 40.0
    return BaseAnalyzer.linear_penalty(max_cc, COMPLEXITY_HIGH, COMPLEXITY_HIGH * 2) * 0.40
