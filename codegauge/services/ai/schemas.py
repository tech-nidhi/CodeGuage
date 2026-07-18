from __future__ import annotations

from typing import TypedDict, Optional, List, Dict, Any
from pydantic import BaseModel, Field


class EngineeringCoachState(TypedDict):
    """
    State definition for the LangGraph Orchestrator.
    """
    submission_id: str
    language: str
    source_code: str
    engineering_report: Dict[str, Any]
    findings: List[Dict[str, Any]]
    user_question: str
    conversation_history: List[Dict[str, str]]
    ai_response: str
    selected_tools: List[str]
    tool_outputs: Dict[str, Any]


class ReviewRequest(BaseModel):
    """
    FastAPI request body validation schema.
    """
    submission_id: str = Field(..., description="ID of the submission to review")
    user_question: str = Field(..., description="Question from the user about the code/report")
    conversation_history: Optional[List[Dict[str, str]]] = Field(
        default_factory=list,
        description="Optional list of previous messages in the chat session, e.g. [{'role': 'user'|'model', 'content': '...'}]"
    )


class ReviewResponse(BaseModel):
    """
    FastAPI response body serialization schema.
    """
    success: bool
    answer: str
    timestamp: str
