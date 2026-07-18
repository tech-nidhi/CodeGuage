"""
CohesionAnalyzer — estimates whether a module has a single, clear purpose.

High cohesion = all functions/classes work toward a common concern.
Low cohesion = a bag of unrelated utilities.

We approximate cohesion through structural signals:
1. Vocabulary overlap — do function names share root words/stems?
2. Import diversity — how many distinct top-level packages are imported?
3. Class-to-function ratio — code organised into classes tends to have
   more explicit domain modelling.
4. Mixed abstraction levels — top-level functions that look like scripts
   mixed with library code (heuristic: if __name__ == '__main__' guard).
"""
from __future__ import annotations

import ast
import re
from collections import Counter

from domain.analysis import Finding, MetricResult, Severity
from engine.analyzers.base import BaseAnalyzer
from engine.ast_parser.ir import IntermediateRepresentation

_WORD_SPLIT_RE = re.compile(r"[_A-Z][a-z0-9]*|[a-z0-9]+")


class CohesionAnalyzer(BaseAnalyzer):
    metric_name = "cohesion"

    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        findings: list[Finding] = []
        signals: dict[str, float] = {}

        # --- Signal 1: Vocabulary overlap ---
        vocab_score, vocab_finding = _vocabulary_overlap(ir)
        signals["vocabulary_overlap"] = vocab_score
        if vocab_finding:
            findings.append(vocab_finding)

        # --- Signal 2: Import diversity ---
        import_score, import_finding = _import_diversity(ir)
        signals["import_diversity"] = import_score
        if import_finding:
            findings.append(import_finding)

        # --- Signal 3: Has a main guard (script mixed with library code) ---
        main_guard_score, main_finding = _main_guard_check(ir)
        signals["main_guard"] = main_guard_score
        if main_finding:
            findings.append(main_finding)

        # --- Signal 4: Module-level variable sprawl ---
        sprawl_score, sprawl_finding = _module_variable_sprawl(ir)
        signals["module_sprawl"] = sprawl_score
        if sprawl_finding:
            findings.append(sprawl_finding)

        # Weighted average of signals (all equal weight for cohesion)
        score = sum(signals.values()) / len(signals)

        return MetricResult(
            metric_name=self.metric_name,
            score=self.clamp(score),
            raw_values={
                "signals": {k: round(v, 2) for k, v in signals.items()},
                "total_functions": ir.total_functions,
                "total_classes": ir.total_classes,
                "total_imports": len(ir.imports),
            },
            findings=findings,
        )


# ---------------------------------------------------------------------------
# Individual signal checks
# ---------------------------------------------------------------------------

def _vocabulary_overlap(ir: IntermediateRepresentation) -> tuple[float, Finding | None]:
    """
    Extract word tokens from all function/class names and measure how much
    vocabulary they share. High overlap → high cohesion.
    """
    names = ir.all_function_names + ir.all_class_names
    if len(names) < 2:
        return 100.0, None

    token_sets = [_tokenize(name) for name in names]
    all_tokens = [t for tokens in token_sets for t in tokens]
    if not all_tokens:
        return 100.0, None

    token_counts = Counter(all_tokens)
    total_tokens = len(all_tokens)
    unique_tokens = len(token_counts)

    # Overlap ratio: tokens that appear in more than one name / total unique tokens
    shared = sum(1 for count in token_counts.values() if count > 1)
    overlap = shared / unique_tokens

    score = self.clamp(overlap * 100.0) if hasattr(self, "clamp") else max(0.0, min(100.0, overlap * 100.0))

    finding = None
    if overlap < 0.2 and len(names) > 3:
        finding = Finding(
            type="low_vocabulary_cohesion",
            severity=Severity.INFO,
            message=(
                f"Function and class names share little common vocabulary ({overlap:.0%} overlap). "
                f"This module may be doing too many unrelated things."
            ),
        )

    return max(0.0, min(100.0, overlap * 100.0)), finding


def _import_diversity(ir: IntermediateRepresentation) -> tuple[float, Finding | None]:
    """
    Count distinct top-level packages imported.
    Very high import diversity can indicate low cohesion.
    """
    top_level_packages: set[str] = set()
    for imp in ir.imports:
        if imp.module:
            top_level_packages.add(imp.module.split(".")[0])
        else:
            for name in imp.names:
                top_level_packages.add(name.split(".")[0])

    pkg_count = len(top_level_packages)

    # Gentle penalty above 8 distinct packages
    if pkg_count <= 8:
        score = 100.0
    else:
        score = max(40.0, 100.0 - (pkg_count - 8) * 7.5)

    finding = None
    if pkg_count > 12:
        finding = Finding(
            type="high_import_diversity",
            severity=Severity.INFO,
            message=(
                f"This module imports from {pkg_count} distinct packages. "
                f"High import diversity can indicate a module that handles too many concerns."
            ),
        )

    return score, finding


def _main_guard_check(ir: IntermediateRepresentation) -> tuple[float, Finding | None]:
    """
    Detect if __name__ == '__main__' script logic is mixed with library functions.
    Script-style entrypoints in library modules reduce cohesion.
    """
    has_main_guard = False
    has_library_code = ir.total_functions > 0 or ir.total_classes > 0

    for node in ast.walk(ir.tree):
        if isinstance(node, ast.If):
            test = node.test
            if (
                isinstance(test, ast.Compare)
                and isinstance(test.left, ast.Name)
                and test.left.id == "__name__"
            ):
                has_main_guard = True
                break

    if has_main_guard and has_library_code:
        return 70.0, Finding(
            type="script_mixed_with_library",
            severity=Severity.INFO,
            message=(
                "This module mixes library functions with a __main__ script guard. "
                "Consider separating the script entrypoint into its own file."
            ),
        )

    return 100.0, None


def _module_variable_sprawl(ir: IntermediateRepresentation) -> tuple[float, Finding | None]:
    """
    Count module-level variable assignments (not inside functions/classes).
    Many top-level variables with no clear grouping suggest ad-hoc structure.
    """
    module_level_assigns = 0
    for node in ir.tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            module_level_assigns += 1

    if module_level_assigns <= 5:
        return 100.0, None
    if module_level_assigns <= 15:
        score = 100.0 - (module_level_assigns - 5) * 3.0
        return score, None

    return 60.0, Finding(
        type="module_variable_sprawl",
        severity=Severity.INFO,
        message=(
            f"This module has {module_level_assigns} top-level variable assignments. "
            f"Consider grouping related constants into a dataclass or config object."
        ),
    )


def _tokenize(name: str) -> list[str]:
    """Split a snake_case or camelCase/PascalCase name into lowercase tokens."""
    return [token.lower() for token in _WORD_SPLIT_RE.findall(name) if len(token) > 1]


# Patch the vocabulary overlap function to use the clamp method properly
def _vocabulary_overlap_fixed(ir: IntermediateRepresentation) -> tuple[float, Finding | None]:
    names = ir.all_function_names + ir.all_class_names
    if len(names) < 2:
        return 100.0, None

    token_sets = [_tokenize(name) for name in names]
    all_tokens = [t for tokens in token_sets for t in tokens]
    if not all_tokens:
        return 100.0, None

    token_counts = Counter(all_tokens)
    unique_tokens = len(token_counts)
    shared = sum(1 for count in token_counts.values() if count > 1)
    overlap = shared / unique_tokens

    finding = None
    if overlap < 0.2 and len(names) > 3:
        finding = Finding(
            type="low_vocabulary_cohesion",
            severity=Severity.INFO,
            message=(
                f"Function and class names share little common vocabulary ({overlap:.0%} overlap). "
                f"This module may be doing too many unrelated things."
            ),
        )

    return max(0.0, min(100.0, overlap * 100.0)), finding


# Replace with the fixed version
_vocabulary_overlap = _vocabulary_overlap_fixed
