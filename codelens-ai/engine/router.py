from __future__ import annotations

import logging
from typing import Callable

from domain.analysis import AnalysisResult
from domain.errors import LanguageNotSupportedError
from domain.submission import Language

logger = logging.getLogger(__name__)

# Registry mapping Language -> Callable[[submission_id, source_code], AnalysisResult]
_ANALYSIS_ROUTER: dict[Language, Callable[[str, str], AnalysisResult]] = {}


def register_analyzer(
    language: Language,
    analyzer_func: Callable[[str, str], AnalysisResult],
) -> None:
    """Register an analysis handler for a specific programming language."""
    _ANALYSIS_ROUTER[language] = analyzer_func
    logger.info("Registered analyzer for language: %s", language.value)


def route_and_analyze(
    language: Language,
    submission_id: str,
    source_code: str,
) -> AnalysisResult:
    """
    Route a submission to its language-specific analyzer.
    Raises LanguageNotSupportedError if no handler is registered.
    """
    if language not in _ANALYSIS_ROUTER:
        logger.warning(
            "Attempted to route unsupported language: %s", language.value
        )
        raise LanguageNotSupportedError(language.value)

    analyzer_func = _ANALYSIS_ROUTER[language]
    return analyzer_func(submission_id, source_code)
