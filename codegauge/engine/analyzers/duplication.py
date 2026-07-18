"""
DuplicationAnalyzer — detects structural code clones via AST node-type fingerprinting.

Rather than text diffing (which misses renamed-variable clones), we compare
sequences of AST node types within function bodies. Two blocks are considered
structurally similar if their node-type fingerprints match above a threshold.

This catches:
- Copy-pasted blocks with only variable names changed
- Repeated patterns that should be extracted into a shared helper
"""
from __future__ import annotations

import ast
from collections import defaultdict
from dataclasses import dataclass, field

from config.constants import MIN_DUPLICATE_BLOCK_SIZE
from domain.analysis import Finding, MetricResult, Severity
from engine.analyzers.base import BaseAnalyzer
from engine.ast_parser.ir import FunctionInfo, IntermediateRepresentation


@dataclass
class _FunctionFingerprint:
    name: str
    lineno: int
    fingerprint: tuple[str, ...]  # sequence of AST node type names


@dataclass
class _ClonePair:
    func_a: str
    func_b: str
    line_a: int
    line_b: int
    similarity: float


class DuplicationAnalyzer(BaseAnalyzer):
    metric_name = "duplication"

    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        if len(ir.functions) < 2:
            return MetricResult(
                metric_name=self.metric_name,
                score=100.0,
                raw_values={
                    "functions_analyzed": len(ir.functions),
                    "clone_pairs": 0,
                    "duplication_ratio": 0.0,
                },
                findings=[],
            )

        fingerprints = [_fingerprint(f) for f in ir.functions if f.node is not None]
        clone_pairs = _find_clones(fingerprints)

        findings: list[Finding] = []
        for pair in clone_pairs:
            findings.append(Finding(
                type="structural_clone",
                severity=Severity.WARNING,
                message=(
                    f"Functions '{pair.func_a}' (line {pair.line_a}) and "
                    f"'{pair.func_b}' (line {pair.line_b}) are {pair.similarity:.0%} structurally similar. "
                    f"Consider extracting shared logic into a helper function."
                ),
                line=pair.line_a,
                symbol=pair.func_a,
            ))

        duplication_ratio = len(clone_pairs) / max(1, len(fingerprints))
        score = self.clamp(100.0 - (duplication_ratio * 100.0) - (len(clone_pairs) * 15.0))

        return MetricResult(
            metric_name=self.metric_name,
            score=score,
            raw_values={
                "functions_analyzed": len(fingerprints),
                "clone_pairs": len(clone_pairs),
                "duplication_ratio": round(duplication_ratio, 3),
                "clones": [
                    {
                        "func_a": p.func_a, "line_a": p.line_a,
                        "func_b": p.func_b, "line_b": p.line_b,
                        "similarity": round(p.similarity, 3),
                    }
                    for p in clone_pairs
                ],
            },
            findings=findings,
        )


def _fingerprint(func: FunctionInfo) -> _FunctionFingerprint:
    """
    Produce a node-type fingerprint for a function.
    We collect the type names of all descendant nodes in BFS order,
    excluding the function definition itself.
    """
    if func.node is None:
        return _FunctionFingerprint(name=func.name, lineno=func.lineno, fingerprint=())

    nodes = []
    for node in ast.walk(func.node):
        # Skip the root FunctionDef itself
        if node is func.node:
            continue
        nodes.append(type(node).__name__)

    return _FunctionFingerprint(
        name=func.name,
        lineno=func.lineno,
        fingerprint=tuple(nodes),
    )


def _find_clones(fingerprints: list[_FunctionFingerprint]) -> list[_ClonePair]:
    """
    Compare all function pairs. Flag pairs where similarity >= 0.75
    and both functions have at least MIN_DUPLICATE_BLOCK_SIZE nodes.
    """
    clones: list[_ClonePair] = []

    for i in range(len(fingerprints)):
        for j in range(i + 1, len(fingerprints)):
            a = fingerprints[i]
            b = fingerprints[j]

            if len(a.fingerprint) < MIN_DUPLICATE_BLOCK_SIZE or len(b.fingerprint) < MIN_DUPLICATE_BLOCK_SIZE:
                continue

            similarity = _jaccard_similarity(a.fingerprint, b.fingerprint)
            if similarity >= 0.75:
                clones.append(_ClonePair(
                    func_a=a.name, line_a=a.lineno,
                    func_b=b.name, line_b=b.lineno,
                    similarity=similarity,
                ))

    return clones


def _jaccard_similarity(a: tuple[str, ...], b: tuple[str, ...]) -> float:
    """
    Jaccard similarity on multisets of node type names.
    More robust than simple set intersection for code with repeated constructs.
    """
    count_a: dict[str, int] = defaultdict(int)
    count_b: dict[str, int] = defaultdict(int)

    for item in a:
        count_a[item] += 1
    for item in b:
        count_b[item] += 1

    all_keys = set(count_a) | set(count_b)
    intersection = sum(min(count_a[k], count_b[k]) for k in all_keys)
    union = sum(max(count_a[k], count_b[k]) for k in all_keys)

    return intersection / union if union > 0 else 0.0
