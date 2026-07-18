from __future__ import annotations

from typing import Dict, Any, List
from services.ai.schemas import EngineeringCoachState


def read_engineering_report(state: EngineeringCoachState) -> str:
    """
    Tool to extract and format overall score, dimension scores, and metric weights.
    """
    report = state.get("engineering_report") or {}
    overall_score = report.get("overall_score", 0.0)
    
    # Extract dimensions
    quality_report = report.get("quality_report", {})
    dimensions = quality_report.get("dimensions", {})
    
    formatted_dims = []
    for dim_name, dim_data in dimensions.items():
        score = dim_data.get("score", 0.0)
        weight = dim_data.get("weight", 0.0)
        formatted_dims.append(f"- {dim_name.capitalize()}: Score {score:.1f}/100 (Weight: {weight:.2f})")
        
    metric_weights = quality_report.get("metric_weights", {})
    formatted_weights = []
    for metric, w in metric_weights.items():
        formatted_weights.append(f"  - {metric}: Weight {w:.2f}")

    return f"""=== Deterministic Engineering Report ===
Overall Score: {overall_score:.1f}/100

Dimension Scores:
{chr(10).join(formatted_dims) if formatted_dims else 'None'}

Metric Weightings:
{chr(10).join(formatted_weights) if formatted_weights else 'None'}
"""


def read_findings(state: EngineeringCoachState) -> str:
    """
    Tool to extract and format granular code quality findings.
    """
    findings = state.get("findings") or []
    if not findings:
        return "=== Granular Findings ===\nNo quality issues or warnings were flagged in this submission."

    formatted_findings = []
    for idx, f in enumerate(findings, 1):
        metric = f.get("metric_name", "general")
        severity = f.get("severity", "info").upper()
        message = f.get("message", "")
        line = f.get("line")
        symbol = f.get("symbol", "")
        
        loc_str = f"Line {line}" if line is not None else "Global"
        if symbol:
            loc_str += f" (in `{symbol}`)"
            
        formatted_findings.append(
            f"{idx}. [{severity}] Metric: {metric} | Location: {loc_str}\n   Warning: {message}"
        )

    return "=== Granular Findings ===\n" + "\n\n".join(formatted_findings)


def read_source_code(state: EngineeringCoachState) -> str:
    """
    Tool to retrieve the raw code text.
    """
    code = state.get("source_code") or ""
    lang = state.get("language") or "unknown"
    return f"=== Source Code ({lang.upper()}) ===\n{code}"


def read_previous_analyses(state: EngineeringCoachState) -> str:
    """
    Tool to retrieve historical/latest analyses snapshots.
    For now, return the current analysis report as the latest baseline.
    """
    report = state.get("engineering_report") or {}
    overall_score = report.get("overall_score", 0.0)
    analyzed_at = report.get("analyzed_at", "N/A")
    
    return f"""=== Previous Analysis History ===
Baseline Analysis:
- Date: {analyzed_at}
- Score: {overall_score:.1f}/100
- Note: This is the latest and active report snapshot.
"""
