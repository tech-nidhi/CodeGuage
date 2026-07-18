from __future__ import annotations

import pytest
from unittest.mock import MagicMock, patch
from services.ai.schemas import EngineeringCoachState
from services.ai.tools import (
    read_engineering_report,
    read_findings,
    read_source_code,
    read_previous_analyses
)
from services.ai.graph import build_coach_graph
from services.ai.agent import EngineeringCoachAgent


def test_tools_formatting():
    """
    Test individual coach text-formatting tools.
    """
    state: EngineeringCoachState = {
        "submission_id": "test-id",
        "language": "python",
        "source_code": "def hello(): pass",
        "engineering_report": {
            "overall_score": 85.5,
            "analyzed_at": "2026-07-17T12:00:00Z",
            "quality_report": {
                "dimensions": {
                    "readability": {"score": 90.0, "weight": 0.4}
                },
                "metric_weights": {
                    "complexity": 0.3
                }
            }
        },
        "findings": [
            {
                "metric_name": "complexity",
                "severity": "warning",
                "message": "Nesting is too high.",
                "line": 12,
                "symbol": "hello"
            }
        ],
        "user_question": "Explain my score",
        "conversation_history": [],
        "ai_response": "",
        "selected_tools": [],
        "tool_outputs": {}
    }

    # Test report formatting
    report_output = read_engineering_report(state)
    assert "Overall Score: 85.5" in report_output
    assert "Readability: Score 90.0/100" in report_output

    # Test findings formatting
    findings_output = read_findings(state)
    assert "[WARNING] Metric: complexity" in findings_output
    assert "Line 12 (in `hello`)" in findings_output

    # Test code retrieval
    code_output = read_source_code(state)
    assert "def hello(): pass" in code_output

    # Test history retrieval
    history_output = read_previous_analyses(state)
    assert "Score: 85.5/100" in history_output


def test_graph_compilation():
    """
    Verify that StateGraph parses entry points and compiles cleanly.
    """
    graph = build_coach_graph()
    assert graph is not None
    assert hasattr(graph, "invoke")


@patch("services.ai.graph.get_gemini_client")
def test_coach_agent_run(mock_get_client):
    """
    Verify the Orchestrator runs planning, executing tools, and returning model reasoning.
    """
    # Mock Gemini client response
    mock_model = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "This is a mock senior engineering response."
    mock_model.generate_content.return_value = mock_response
    mock_get_client.return_value = mock_model

    agent = EngineeringCoachAgent()
    response = agent.run(
        submission_id="test-id",
        language="python",
        source_code="def main(): pass",
        engineering_report={"overall_score": 90.0},
        findings=[],
        user_question="Would Google accept this?",
        conversation_history=[]
    )

    assert response == "This is a mock senior engineering response."
    # Ensure generate_content was called
    assert mock_model.generate_content.call_count >= 1
