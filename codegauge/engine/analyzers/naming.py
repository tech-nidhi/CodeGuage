"""
NamingAnalyzer — evaluates quality of identifiers across the codebase.

Checks:
- Single-character names (except well-known loop vars i, j, k, n, x, y)
- Generic/meaningless names (data, temp, result, val, etc.)
- Non-snake_case function and variable names
- Non-PascalCase class names
- Overly long names
- Names shorter than MIN_NAME_LENGTH
"""
from __future__ import annotations

import ast
import re

from config.constants import GENERIC_NAMES, MAX_NAME_LENGTH, MIN_NAME_LENGTH
from domain.analysis import Finding, MetricResult, Severity
from engine.analyzers.base import BaseAnalyzer
from engine.ast_parser.ir import IntermediateRepresentation

# Single-char names that are broadly accepted in Python
_ACCEPTABLE_SINGLE_CHAR = frozenset({"i", "j", "k", "n", "x", "y", "z", "_"})

_SNAKE_CASE_RE = re.compile(r"^[a-z_][a-z0-9_]*$")
_PASCAL_CASE_RE = re.compile(r"^[A-Z][a-zA-Z0-9]*$")
_SCREAMING_SNAKE_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")  # constants are OK


class NamingAnalyzer(BaseAnalyzer):
    metric_name = "naming"

    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        findings: list[Finding] = []
        total_names = 0
        violation_count = 0

        # --- Function names ---
        for func in ir.functions:
            total_names += 1
            violations = _check_function_name(func.name, func.lineno)
            findings.extend(violations)
            violation_count += len(violations)

        # --- Class names ---
        for cls in ir.classes:
            total_names += 1
            violations = _check_class_name(cls.name, cls.lineno)
            findings.extend(violations)
            violation_count += len(violations)

        # --- Variable / assignment names ---
        for name, lineno in ir.all_names:
            # Skip dunder names, private names prefixed with _, and 'self'/'cls'
            if name in ("self", "cls") or name.startswith("__"):
                continue
            total_names += 1
            violations = _check_variable_name(name, lineno)
            findings.extend(violations)
            violation_count += len(violations)

        # --- Parameter names (via function IR) ---
        for func in ir.functions:
            for param in func.parameters:
                pname = param.name.lstrip("*")
                if pname in ("self", "cls") or not pname:
                    continue
                total_names += 1
                violations = _check_variable_name(pname, func.lineno)
                findings.extend(violations)
                violation_count += len(violations)

        if total_names == 0:
            score = 100.0
        else:
            violation_rate = violation_count / total_names
            score = self.clamp(100.0 - (violation_rate * 150.0))

        return MetricResult(
            metric_name=self.metric_name,
            score=score,
            raw_values={
                "total_names_checked": total_names,
                "violations": violation_count,
                "violation_rate": round(violation_count / max(total_names, 1), 3),
            },
            findings=findings,
        )


# ---------------------------------------------------------------------------
# Per-name checks
# ---------------------------------------------------------------------------

def _check_function_name(name: str, lineno: int) -> list[Finding]:
    findings = []
    # Dunder methods are exempt
    if name.startswith("__") and name.endswith("__"):
        return findings
    if not _SNAKE_CASE_RE.match(name):
        findings.append(Finding(
            type="non_snake_case_function",
            severity=Severity.WARNING,
            message=f"Function '{name}' should use snake_case naming.",
            line=lineno,
            symbol=name,
        ))
    if name in GENERIC_NAMES:
        findings.append(Finding(
            type="generic_function_name",
            severity=Severity.WARNING,
            message=f"Function name '{name}' is too generic. Use a name that describes what it does.",
            line=lineno,
            symbol=name,
        ))
    if len(name) == 1 and name not in _ACCEPTABLE_SINGLE_CHAR:
        findings.append(Finding(
            type="single_char_function_name",
            severity=Severity.WARNING,
            message=f"Function name '{name}' is a single character. Use a descriptive name.",
            line=lineno,
            symbol=name,
        ))
    if len(name) > MAX_NAME_LENGTH:
        findings.append(Finding(
            type="excessively_long_name",
            severity=Severity.INFO,
            message=f"Function name '{name}' is {len(name)} characters. Consider shortening.",
            line=lineno,
            symbol=name,
        ))
    return findings


def _check_class_name(name: str, lineno: int) -> list[Finding]:
    findings = []
    if not _PASCAL_CASE_RE.match(name):
        findings.append(Finding(
            type="non_pascal_case_class",
            severity=Severity.WARNING,
            message=f"Class '{name}' should use PascalCase naming.",
            line=lineno,
            symbol=name,
        ))
    if len(name) > MAX_NAME_LENGTH:
        findings.append(Finding(
            type="excessively_long_name",
            severity=Severity.INFO,
            message=f"Class name '{name}' is {len(name)} characters. Consider shortening.",
            line=lineno,
            symbol=name,
        ))
    return findings


def _check_variable_name(name: str, lineno: int) -> list[Finding]:
    findings = []
    clean = name.lstrip("*")

    # Constants (SCREAMING_SNAKE) are fine
    if _SCREAMING_SNAKE_RE.match(clean):
        return findings

    if len(clean) == 1 and clean not in _ACCEPTABLE_SINGLE_CHAR:
        findings.append(Finding(
            type="single_char_variable",
            severity=Severity.WARNING,
            message=f"Variable '{clean}' is a single character. Use a descriptive name.",
            line=lineno,
            symbol=clean,
        ))
        return findings  # don't pile on more findings for the same name

    if 1 < len(clean) < MIN_NAME_LENGTH:
        findings.append(Finding(
            type="short_variable_name",
            severity=Severity.INFO,
            message=f"Variable '{clean}' is very short ({len(clean)} chars). Consider a more descriptive name.",
            line=lineno,
            symbol=clean,
        ))

    if clean in GENERIC_NAMES:
        findings.append(Finding(
            type="generic_variable_name",
            severity=Severity.INFO,
            message=f"Variable '{clean}' is a generic name. Use a name that conveys meaning.",
            line=lineno,
            symbol=clean,
        ))

    if not _SNAKE_CASE_RE.match(clean) and not _SCREAMING_SNAKE_RE.match(clean):
        findings.append(Finding(
            type="non_snake_case_variable",
            severity=Severity.WARNING,
            message=f"Variable '{clean}' should use snake_case naming.",
            line=lineno,
            symbol=clean,
        ))

    if len(clean) > MAX_NAME_LENGTH:
        findings.append(Finding(
            type="excessively_long_name",
            severity=Severity.INFO,
            message=f"Variable '{clean}' is {len(clean)} characters. Consider shortening.",
            line=lineno,
            symbol=clean,
        ))

    return findings
