"""
Analysis Pipeline — orchestrates the full analysis run for a single submission.

Responsibilities:
- Call the AST parser
- Run each analyzer against the IR
- Aggregate scores
- Return a fully-formed AnalysisResult
"""
from __future__ import annotations

import logging

from config.settings import settings
from domain.analysis import AnalysisResult, Finding, MetricResult, Severity
from domain.errors import AnalysisError, ParseError
from domain.submission import Language
from engine.analyzers.base import BaseAnalyzer
from engine.analyzers.cohesion import CohesionAnalyzer
from engine.analyzers.complexity import ComplexityAnalyzer
from engine.analyzers.duplication import DuplicationAnalyzer
from engine.analyzers.edge_cases import EdgeCaseAnalyzer
from engine.analyzers.functions import FunctionAnalyzer
from engine.analyzers.naming import NamingAnalyzer
from engine.analyzers.nesting import NestingAnalyzer
from engine.ast_parser.parser import PythonParser
from engine.ast_parser.java_parser import JavaParser
from engine.router import register_analyzer, route_and_analyze
from engine.scoring.aggregator import compute as aggregate_scores

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Registered analyzers — order does not affect results, but determines the
# order findings appear in responses. Logical ordering: structure first,
# then style, then quality signals.
# ---------------------------------------------------------------------------
_ANALYZERS: list[BaseAnalyzer] = [
    ComplexityAnalyzer(),
    NestingAnalyzer(),
    FunctionAnalyzer(),
    NamingAnalyzer(),
    EdgeCaseAnalyzer(),
    DuplicationAnalyzer(),
    CohesionAnalyzer(),
]


def run_analysis_for_ir(ir: IntermediateRepresentation, submission_id: str) -> AnalysisResult:
    """Run all registered analyzers against a Common IR and aggregate scores."""
    # Run each analyzer
    metric_results: list[MetricResult] = []

    for analyzer in _ANALYZERS:
        try:
            result = analyzer.analyze(ir)
            metric_results.append(result)
            logger.debug(
                "analyzer completed",
                extra={
                    "submission_id": submission_id,
                    "metric": analyzer.metric_name,
                    "score": result.score,
                },
            )
        except Exception as exc:
            logger.exception(
                "analyzer failed",
                extra={
                    "submission_id": submission_id,
                    "metric": analyzer.metric_name,
                },
            )
            metric_results.append(
                MetricResult(
                    metric_name=analyzer.metric_name,
                    score=0.0,
                    raw_values={"error": str(exc)},
                    findings=[
                        Finding(
                            type="analyzer_error",
                            severity=Severity.ERROR,
                            message=(
                                f"The {analyzer.metric_name} analyzer encountered an unexpected error "
                                f"and could not complete. This metric scored 0."
                            ),
                        )
                    ],
                )
            )

    # Aggregate scores
    aggregated = aggregate_scores(metric_results)

    logger.info(
        "run_analysis_for_ir completed",
        extra={
            "submission_id": submission_id,
            "overall_score": aggregated.overall_score,
            "missing_metrics": aggregated.missing_metrics,
        },
    )

    return AnalysisResult.create_success(
        submission_id=submission_id,
        analyzer_version=settings.analyzer_version,
        overall_score=aggregated.overall_score,
        metrics=metric_results,
        quality_report=aggregated.quality_report,
    )


def run_python_analysis(submission_id: str, source_code: str) -> AnalysisResult:
    """Execute the Python AST analysis pipeline."""
    logger.info("pipeline.run_python_analysis started", extra={"submission_id": submission_id})
    try:
        ir = PythonParser().parse(source_code)
    except ParseError as exc:
        logger.warning(
            "pipeline.run_python_analysis parse failed",
            extra={"submission_id": submission_id, "error": str(exc)},
        )
        return AnalysisResult.create_failure(
            submission_id=submission_id,
            analyzer_version=settings.analyzer_version,
            parse_error=str(exc),
        )
    except Exception as exc:
        logger.exception(
            "pipeline.run_python_analysis unexpected parse error",
            extra={"submission_id": submission_id},
        )
        return AnalysisResult.create_failure(
            submission_id=submission_id,
            analyzer_version=settings.analyzer_version,
            parse_error=f"Unexpected parser error: {exc}",
        )

    return run_analysis_for_ir(ir, submission_id)


def run_java_analysis(submission_id: str, source_code: str) -> AnalysisResult:
    """Execute the Java Tree-sitter analysis pipeline."""
    logger.info("pipeline.run_java_analysis started", extra={"submission_id": submission_id})
    try:
        ir = JavaParser().parse(source_code)
    except ParseError as exc:
        logger.warning(
            "pipeline.run_java_analysis parse failed",
            extra={"submission_id": submission_id, "error": str(exc)},
        )
        return AnalysisResult.create_failure(
            submission_id=submission_id,
            analyzer_version=settings.analyzer_version,
            parse_error=str(exc),
        )
    except Exception as exc:
        logger.exception(
            "pipeline.run_java_analysis unexpected parse error",
            extra={"submission_id": submission_id},
        )
        return AnalysisResult.create_failure(
            submission_id=submission_id,
            analyzer_version=settings.analyzer_version,
            parse_error=f"Unexpected parser error: {exc}",
        )

    return run_analysis_for_ir(ir, submission_id)


# Register the Python and Java analyzers in the routing layer
register_analyzer(Language.PYTHON, run_python_analysis)
register_analyzer(Language.JAVA, run_java_analysis)


def run(
    submission_id: str,
    source_code: str,
    language: Language = Language.PYTHON,
) -> AnalysisResult:
    """
    Execute the analysis pipeline for a submission based on its language.
    Forwards compatibility parameter: language defaults to Language.PYTHON.
    """
    return route_and_analyze(language, submission_id, source_code)


def get_registered_analyzers() -> list[str]:
    """Return the metric names of all registered analyzers. Useful for health checks."""
    return [a.metric_name for a in _ANALYZERS]
