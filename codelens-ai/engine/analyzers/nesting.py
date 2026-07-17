"""
NestingAnalyzer — measures block nesting depth.

Deep nesting is a strong signal of complex, hard-to-read logic.
Each level of if/for/while/with/try adds one level of depth.

We measure:
- Maximum nesting depth in the entire file
- Number of functions that exceed the threshold
- Number of individual blocks that exceed the threshold
"""
from __future__ import annotations

import ast
from dataclasses import dataclass

from config.constants import MAX_NESTING_DEPTH
from domain.analysis import Finding, MetricResult, Severity
from engine.analyzers.base import BaseAnalyzer
from engine.ast_parser.ir import FunctionInfo, IntermediateRepresentation

# Node types that add one level of nesting
_NESTING_NODES = (
    ast.If,
    ast.For,
    ast.While,
    ast.With,
    ast.AsyncWith,
    ast.AsyncFor,
    ast.Try,
    ast.ExceptHandler,
)


@dataclass
class _DepthResult:
    max_depth: int
    violations: list[tuple[int, int]]  # (lineno, depth) for each violation


class NestingAnalyzer(BaseAnalyzer):
    metric_name = "nesting"

    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        findings: list[Finding] = []
        file_max_depth = 0
        deep_block_count = 0
        functions_with_deep_nesting = 0
        per_function_depths: list[dict] = []

        for func in ir.functions:
            if func.node is None:
                continue
            result = _measure_depth(func.node)
            file_max_depth = max(file_max_depth, result.max_depth)
            deep_block_count += len(result.violations)

            per_function_depths.append({
                "name": func.name,
                "line": func.lineno,
                "max_depth": result.max_depth,
            })

            if result.violations:
                functions_with_deep_nesting += 1
                findings.append(Finding(
                    type="deep_nesting",
                    severity=Severity.WARNING if result.max_depth <= MAX_NESTING_DEPTH + 2 else Severity.ERROR,
                    message=(
                        f"Function '{func.name}' reaches nesting depth {result.max_depth} "
                        f"(threshold: {MAX_NESTING_DEPTH}). Consider early returns or extracting logic."
                    ),
                    line=func.lineno,
                    symbol=func.name,
                ))

                # Annotate the deepest violation line
                for lineno, depth in result.violations:
                    findings.append(Finding(
                        type="deep_nesting_block",
                        severity=Severity.INFO,
                        message=f"Block at depth {depth} exceeds the recommended maximum of {MAX_NESTING_DEPTH}.",
                        line=lineno,
                        symbol=func.name,
                    ))

        # Score: starts at 100, penalise per deep block and per exceeded depth level
        penalty = (deep_block_count * 10.0) + max(0, file_max_depth - MAX_NESTING_DEPTH) * 15.0
        score = self.clamp(100.0 - penalty)

        return MetricResult(
            metric_name=self.metric_name,
            score=score,
            raw_values={
                "file_max_depth": file_max_depth,
                "threshold": MAX_NESTING_DEPTH,
                "deep_block_count": deep_block_count,
                "functions_with_deep_nesting": functions_with_deep_nesting,
                "per_function": per_function_depths,
            },
            findings=findings,
        )


def _measure_depth(root: ast.AST) -> _DepthResult:
    """
    Walk the AST rooted at `root` and measure nesting depth.
    Returns the maximum depth and a list of (lineno, depth) for all violations.
    """
    max_depth = 0
    violations: list[tuple[int, int]] = []

    def _walk(node: ast.AST, depth: int) -> None:
        nonlocal max_depth

        is_nesting = isinstance(node, _NESTING_NODES)
        current_depth = depth + (1 if is_nesting else 0)
        max_depth = max(max_depth, current_depth)

        if is_nesting and current_depth > MAX_NESTING_DEPTH:
            lineno = getattr(node, "lineno", None)
            if lineno:
                violations.append((lineno, current_depth))

        for child in ast.iter_child_nodes(node):
            _walk(child, current_depth)

    _walk(root, 0)
    return _DepthResult(max_depth=max_depth, violations=violations)
