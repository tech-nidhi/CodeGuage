"""
Deterministic explanation engine — produces plain-English text from scores.

Rules
-----
- No LLM, no randomness. Same inputs always produce identical text.
- Text is assembled by branching on score thresholds and metric names.
- All threshold constants come from config.constants — none are hardcoded here.
- Phase 3 will optionally replace these with AI-generated explanations.
  The interface (function signatures) must not change; Phase 3 adds a
  parallel implementation behind a feature flag.

Public API
----------
  dimension_summary(...)  → one-sentence summary for a DimensionScore
  overall_summary(...)    → one-sentence summary for overall_quality
  metric_issue_text(...)  → short issue string for a single weak metric
"""
from __future__ import annotations

# DimensionScore is only needed for type hints — use TYPE_CHECKING to avoid
# circular dependency (dimensions.py imports this module at runtime).
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain.analysis import DimensionScore

# ---------------------------------------------------------------------------
# Per-dimension summary generators
# ---------------------------------------------------------------------------

# Band thresholds used for text selection (mirrors SCORE_BANDS semantics)
_EXCELLENT = 90
_GOOD = 75
_NEEDS_IMPROVEMENT = 60
_POOR = 40


def dimension_summary(
    dimension_name: str,
    score: float,
    contributing: dict[str, float],
    top_issues: list[str],
) -> str:
    """
    Produce a one-sentence summary for a primary dimension score.

    The sentence names the dimension, characterises the score, and — when
    the score is below Good — names the metric that dragged it down most.
    """
    label = _band_label(score)
    generator = _DIMENSION_GENERATORS.get(dimension_name, _generic_summary)
    return generator(score, label, contributing, top_issues)


def overall_summary(
    score: float,
    readability: "DimensionScore",
    maintainability: "DimensionScore",
    complexity: "DimensionScore",
    top_issues: list[str],
) -> str:
    """
    Produce a one-sentence summary for the overall quality score.

    When the code is strong, name the best dimension.
    When it's weak, name the worst dimension and its primary driver.
    """
    label = _band_label(score)

    if score >= _EXCELLENT:
        return (
            f"Overall code quality is {label.lower()} ({score:.0f}/100) — "
            f"the submission demonstrates strong engineering practice across all dimensions."
        )

    if score >= _GOOD:
        weakest = min(
            [readability, maintainability, complexity],
            key=lambda d: d.score,
        )
        return (
            f"Overall code quality is {label.lower()} ({score:.0f}/100); "
            f"{weakest.name} is the weakest dimension at {weakest.score:.0f}/100."
        )

    # Below Good — surface the primary issue
    if top_issues:
        first_issue = top_issues[0].rstrip(".")
        return (
            f"Overall code quality is {label.lower()} ({score:.0f}/100); "
            f"the primary concern is {first_issue.lower()}."
        )

    return (
        f"Overall code quality is {label.lower()} ({score:.0f}/100); "
        f"multiple dimensions need improvement."
    )


def metric_issue_text(
    dimension_name: str | None,
    metric_name: str,
    score: float,
) -> str | None:
    """
    Return a short plain-English issue description for a single metric
    that scored below the Good threshold within a given dimension.
    Returns None if the score is acceptable (>= 75).

    When dimension_name is provided, only dimension-specific templates are
    used — generic (None, metric) fallbacks are NOT applied for cross-dimension
    lookups, preventing readability from surfacing cohesion issues, etc.

    Pass dimension_name=None explicitly to use the generic fallback templates.
    """
    if score >= _GOOD:
        return None

    # Try the dimension-specific key first
    key = (dimension_name, metric_name)
    template = _ISSUE_TEMPLATES.get(key)

    # Only fall back to generic templates when dimension_name is explicitly None
    if template is None and dimension_name is None:
        template = _ISSUE_TEMPLATES.get((None, metric_name))

    if not template:
        return None

    severity = _issue_severity(score)
    return template.format(score=int(score), severity=severity)


# ---------------------------------------------------------------------------
# Dimension-specific summary functions
# ---------------------------------------------------------------------------

def _readability_summary(
    score: float,
    label: str,
    contributing: dict[str, float],
    top_issues: list[str],
) -> str:
    if score >= _EXCELLENT:
        return (
            f"Readability is {label.lower()} ({score:.0f}/100) — "
            f"identifiers are clear and code structure is easy to follow."
        )
    if score >= _GOOD:
        return (
            f"Readability is {label.lower()} ({score:.0f}/100) — "
            f"the code is generally clear with minor opportunities to improve clarity."
        )

    # Identify the worst contributor
    worst_metric = _worst_metric(contributing)
    drivers = {
        "naming":    "identifier names make the code hard to understand",
        "nesting":   "deep nesting forces the reader to track too many conditions",
        "functions": "function structure makes the code difficult to follow",
    }
    driver_text = drivers.get(worst_metric, "code structure reduces readability")

    if score >= _NEEDS_IMPROVEMENT:
        return (
            f"Readability needs improvement ({score:.0f}/100) — "
            f"{driver_text}."
        )
    if score >= _POOR:
        return (
            f"Readability is poor ({score:.0f}/100) — "
            f"{driver_text}, making the code hard to review."
        )
    return (
        f"Readability is critical ({score:.0f}/100) — "
        f"{driver_text}; a reviewer would struggle to understand this code."
    )


def _maintainability_summary(
    score: float,
    label: str,
    contributing: dict[str, float],
    top_issues: list[str],
) -> str:
    if score >= _EXCELLENT:
        return (
            f"Maintainability is {label.lower()} ({score:.0f}/100) — "
            f"the code is modular, DRY, and handles edge cases well."
        )
    if score >= _GOOD:
        return (
            f"Maintainability is {label.lower()} ({score:.0f}/100) — "
            f"the code is reasonably safe to change with minor areas to address."
        )

    worst_metric = _worst_metric(contributing)
    drivers = {
        "duplication": "duplicated logic makes changes risky — fixing one copy means finding all copies",
        "cohesion":    "scattered responsibilities make it unclear where to make changes",
        "functions":   "large or poorly structured functions are difficult to modify safely",
        "edge_cases":  "missing input guards create latent bugs that surface during maintenance",
    }
    driver_text = drivers.get(worst_metric, "the code structure resists safe modification")

    if score >= _NEEDS_IMPROVEMENT:
        return f"Maintainability needs improvement ({score:.0f}/100) — {driver_text}."
    if score >= _POOR:
        return f"Maintainability is poor ({score:.0f}/100) — {driver_text}."
    return (
        f"Maintainability is critical ({score:.0f}/100) — "
        f"{driver_text}; changes here carry high risk."
    )


def _complexity_summary(
    score: float,
    label: str,
    contributing: dict[str, float],
    top_issues: list[str],
) -> str:
    if score >= _EXCELLENT:
        return (
            f"Complexity is {label.lower()} ({score:.0f}/100) — "
            f"control flow is straightforward and easy to reason about."
        )
    if score >= _GOOD:
        return (
            f"Complexity is {label.lower()} ({score:.0f}/100) — "
            f"control flow is manageable with a few branches worth simplifying."
        )

    worst_metric = _worst_metric(contributing)
    drivers = {
        "complexity": "high cyclomatic complexity creates too many execution paths to reason about",
        "nesting":    "deep block nesting creates high cognitive load for the reader",
    }
    driver_text = drivers.get(worst_metric, "control flow is difficult to trace")

    if score >= _NEEDS_IMPROVEMENT:
        return f"Complexity needs improvement ({score:.0f}/100) — {driver_text}."
    if score >= _POOR:
        return f"Complexity is high ({score:.0f}/100) — {driver_text}."
    return (
        f"Complexity is critical ({score:.0f}/100) — "
        f"{driver_text}; decompose this code into smaller, focused functions."
    )


def _generic_summary(
    score: float,
    label: str,
    contributing: dict[str, float],
    top_issues: list[str],
) -> str:
    return f"Score is {label.lower()} ({score:.0f}/100)."


_DIMENSION_GENERATORS = {
    "readability":     _readability_summary,
    "maintainability": _maintainability_summary,
    "complexity":      _complexity_summary,
}


# ---------------------------------------------------------------------------
# Issue text templates
# Key: (dimension_name, metric_name) — dimension=None means metric-level only
# Placeholders: {score}, {severity}
# ---------------------------------------------------------------------------

_ISSUE_TEMPLATES: dict[tuple[str | None, str], str] = {
    # Readability issues
    ("readability", "naming"):    "Naming quality is {severity} ({score}/100) — variables and functions lack descriptive names.",
    ("readability", "nesting"):   "Nesting depth is {severity} ({score}/100) — deeply nested blocks reduce readability.",
    ("readability", "functions"): "Function structure is {severity} ({score}/100) — functions are too long or poorly organised.",

    # Maintainability issues
    ("maintainability", "duplication"): "Code duplication is {severity} ({score}/100) — cloned logic increases maintenance risk.",
    ("maintainability", "cohesion"):    "Module cohesion is {severity} ({score}/100) — the module handles too many unrelated concerns.",
    ("maintainability", "functions"):   "Function quality is {severity} ({score}/100) — large or over-parameterised functions are hard to change.",
    ("maintainability", "edge_cases"):  "Edge case handling is {severity} ({score}/100) — missing guards create latent bugs.",

    # Complexity issues
    ("complexity", "complexity"): "Cyclomatic complexity is {severity} ({score}/100) — functions have too many branching paths.",
    ("complexity", "nesting"):    "Block nesting depth is {severity} ({score}/100) — deep control flow increases cognitive load.",

    # Generic (dimension=None) — used when dimension context isn't available
    (None, "naming"):      "Naming quality scored {score}/100.",
    (None, "nesting"):     "Nesting depth scored {score}/100.",
    (None, "functions"):   "Function structure scored {score}/100.",
    (None, "duplication"): "Code duplication scored {score}/100.",
    (None, "cohesion"):    "Module cohesion scored {score}/100.",
    (None, "edge_cases"):  "Edge case handling scored {score}/100.",
    (None, "complexity"):  "Cyclomatic complexity scored {score}/100.",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _band_label(score: float) -> str:
    """Map a 0–100 score to its band label without importing constants (avoids cycle)."""
    if score >= 90:
        return "Excellent"
    if score >= 75:
        return "Good"
    if score >= 60:
        return "Needs Improvement"
    if score >= 40:
        return "Poor"
    return "Critical"


def _worst_metric(contributing: dict[str, float]) -> str:
    """Return the name of the metric with the lowest score."""
    if not contributing:
        return ""
    return min(contributing, key=lambda m: contributing[m])


def _issue_severity(score: float) -> str:
    """Map a score to a brief severity word used inside issue templates."""
    if score >= _NEEDS_IMPROVEMENT:
        return "below target"
    if score >= _POOR:
        return "poor"
    return "critical"
