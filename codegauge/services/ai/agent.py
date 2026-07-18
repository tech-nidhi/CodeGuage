from __future__ import annotations

from typing import Dict, Any, List
from services.ai.graph import build_coach_graph
from services.ai.schemas import EngineeringCoachState


class EngineeringCoachAgent:
    """
    Orchestrator Agent class wrapping the LangGraph execution.
    """
    def __init__(self):
        self.graph = build_coach_graph()

    def run(
        self,
        submission_id: str,
        language: str,
        source_code: str,
        engineering_report: Dict[str, Any],
        findings: List[Dict[str, Any]],
        user_question: str,
        conversation_history: List[Dict[str, str]]
    ) -> str:
        """
        Executes the compiled LangGraph with initial state fields.
        """
        initial_state: EngineeringCoachState = {
            "submission_id": submission_id,
            "language": language,
            "source_code": source_code,
            "engineering_report": engineering_report,
            "findings": findings,
            "user_question": user_question,
            "conversation_history": conversation_history,
            "ai_response": "",
            "selected_tools": [],
            "tool_outputs": {}
        }
        
        # Invoke LangGraph
        result = self.graph.invoke(initial_state)
        return result.get("ai_response", "No response generated.")
