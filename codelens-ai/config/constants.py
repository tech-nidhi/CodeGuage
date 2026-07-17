"""
All tunable thresholds and weights live here.
Changing behavior is a config edit, not a code edit.
"""

# ---------------------------------------------------------------------------
# Raw metric weights — used by the flat aggregator to produce overall_score.
# Must sum to 1.0.
# ---------------------------------------------------------------------------
METRIC_WEIGHTS: dict[str, float] = {
    "complexity": 0.20,
    "naming": 0.20,
    "functions": 0.15,
    "nesting": 0.15,
    "edge_cases": 0.15,
    "duplication": 0.10,
    "cohesion": 0.05,
}

# ---------------------------------------------------------------------------
# Dimension scoring framework
#
# Three composite dimensions are computed from subsets of the 7 raw metrics.
# Each dimension maps metric names → relative weights that sum to 1.0.
#
# Design rationale:
#
#   READABILITY — "Can a stranger read this code quickly?"
#     Driven by naming clarity, nesting depth, and function structure.
#     Naming is the strongest signal: a function named `p` is unreadable
#     regardless of how well it's structured.
#
#   MAINTAINABILITY — "Can a teammate safely change this code?"
#     Driven by duplication (clones resist change), cohesion (scattered
#     modules are hard to reason about), function quality (long functions
#     hide side-effects), and edge-case handling (missing guards = latent bugs).
#
#   COMPLEXITY — "How much mental load does this code impose?"
#     Driven by cyclomatic complexity and nesting depth. These are the two
#     most direct measures of cognitive load.
#
#   OVERALL QUALITY — Weighted blend of the three dimensions.
#     Complexity is intentionally weighted slightly less than the other two
#     because a complex problem may legitimately require complex code;
#     readability and maintainability are under the developer's full control.
# ---------------------------------------------------------------------------

DIMENSION_METRIC_WEIGHTS: dict[str, dict[str, float]] = {
    "readability": {
        "naming":    0.50,   # Most direct signal of readability
        "nesting":   0.30,   # Deep nesting forces mental stack-unwinding
        "functions": 0.20,   # Long / poorly structured functions hurt flow
    },
    "maintainability": {
        "duplication": 0.30,  # Copy-paste debt is the enemy of safe change
        "cohesion":    0.25,  # Scattered concerns = unclear ownership
        "functions":   0.25,  # Function quality governs changeability
        "edge_cases":  0.20,  # Missing guards = latent bugs awaiting change
    },
    "complexity": {
        "complexity": 0.65,  # Cyclomatic complexity is the canonical measure
        "nesting":    0.35,  # Nesting amplifies complexity
    },
}

# Weights for combining the three dimensions into overall quality score.
# Must sum to 1.0.
DIMENSION_WEIGHTS: dict[str, float] = {
    "readability":     0.35,
    "maintainability": 0.35,
    "complexity":      0.30,
}

# ---------------------------------------------------------------------------
# Score band labels — applied to any 0-100 score.
# Used in explanations to avoid hard-coded strings outside constants.
# ---------------------------------------------------------------------------
SCORE_BANDS: list[tuple[int, str]] = [
    (90, "Excellent"),
    (75, "Good"),
    (60, "Needs Improvement"),
    (40, "Poor"),
    (0,  "Critical"),
]

# ---------------------------------------------------------------------------
# Complexity thresholds (cyclomatic complexity per function)
# ---------------------------------------------------------------------------
COMPLEXITY_LOW = 5       # score: 100
COMPLEXITY_MEDIUM = 10   # score: 70
COMPLEXITY_HIGH = 15     # score: 40
# Above HIGH → score: 10

# ---------------------------------------------------------------------------
# Naming thresholds
# ---------------------------------------------------------------------------
MIN_NAME_LENGTH = 2          # names shorter than this are flagged
MAX_NAME_LENGTH = 40         # names longer than this are flagged
GENERIC_NAMES = frozenset({
    "data", "result", "temp", "tmp", "val", "value", "obj",
    "x", "y", "z", "i", "j", "k", "n", "m",
    "foo", "bar", "baz", "test", "info", "item", "thing",
})

# ---------------------------------------------------------------------------
# Function thresholds
# ---------------------------------------------------------------------------
MAX_FUNCTION_LINES = 30       # lines per function before penalty
MAX_PARAMETERS = 5            # parameters per function before penalty
MAX_RETURN_POINTS = 4         # return statements per function before penalty

# ---------------------------------------------------------------------------
# Nesting thresholds
# ---------------------------------------------------------------------------
MAX_NESTING_DEPTH = 3         # blocks deeper than this are flagged

# ---------------------------------------------------------------------------
# Duplication thresholds
# ---------------------------------------------------------------------------
MIN_DUPLICATE_BLOCK_SIZE = 3  # minimum AST-node sequences to consider a clone

# ---------------------------------------------------------------------------
# Edge case keywords used to detect guard clauses
# ---------------------------------------------------------------------------
EDGE_CASE_NONE_ATTRS = frozenset({"None", "null", "nil"})
