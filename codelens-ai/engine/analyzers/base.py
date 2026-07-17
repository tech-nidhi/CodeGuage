"""
BaseAnalyzer — the interface every analyzer must implement.

Rules:
- analyze() receives an IR and returns a MetricResult.
- Analyzers are stateless. The same IR in → the same MetricResult out, always.
- Analyzers raise AnalysisError only for unexpected internal failures,
  not for bad code (bad code produces low scores and findings, not exceptions).
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from domain.analysis import MetricResult
from engine.ast_parser.ir import IntermediateRepresentation


class BaseAnalyzer(ABC):
    """Abstract base for all metric analyzers."""

    @property
    @abstractmethod
    def metric_name(self) -> str:
        """Unique key matching a key in config.constants.METRIC_WEIGHTS."""
        ...

    @abstractmethod
    def analyze(self, ir: IntermediateRepresentation) -> MetricResult:
        """
        Run analysis on the given IR and return a MetricResult.
        Must not mutate the IR.
        """
        ...

    # ------------------------------------------------------------------
    # Shared scoring utility — clamps a value to [0.0, 100.0]
    # ------------------------------------------------------------------
    @staticmethod
    def clamp(value: float, lo: float = 0.0, hi: float = 100.0) -> float:
        return max(lo, min(hi, value))

    @staticmethod
    def linear_penalty(value: float, ideal: float, worst: float) -> float:
        """
        Returns a score in [0, 100] that is 100 when value <= ideal
        and 0 when value >= worst, with linear interpolation between.
        """
        if value <= ideal:
            return 100.0
        if value >= worst:
            return 0.0
        return 100.0 * (1.0 - (value - ideal) / (worst - ideal))
