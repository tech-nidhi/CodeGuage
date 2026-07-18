from __future__ import annotations

import os
from typing import Dict, Any, List
import google.generativeai as genai
from langgraph.graph import StateGraph, END

from config.settings import settings
from services.ai.schemas import EngineeringCoachState
from services.ai.prompts import SYSTEM_PROMPT, PLANNER_PROMPT_TEMPLATE
from services.ai.tools import (
    read_engineering_report,
    read_findings,
    read_source_code,
    read_previous_analyses
)

# Active Gemini Model
MODEL_NAME = "gemini-1.5-pro"


def get_gemini_client():
    """
    Initialize and return the configured GenerativeModel client.
    """
    api_key = settings.gemini_api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(MODEL_NAME)


def planner_node(state: EngineeringCoachState) -> Dict[str, Any]:
    """
    Planner Node: Analyzes the question and selects necessary tools using Gemini.
    """
    question = state.get("user_question", "")
    submission_id = state.get("submission_id", "")
    language = state.get("language", "")
    
    # Initialize list of selected tools
    selected_tools = []
    
    model = get_gemini_client()
    if not model:
        # Fallback to defaults if no API key is present (skip planning, use all tools)
        return {"selected_tools": ["read_engineering_report", "read_findings", "read_source_code"]}
        
    prompt = PLANNER_PROMPT_TEMPLATE.format(
        question=question,
        submission_id=submission_id,
        language=language
    )
    
    try:
        response = model.generate_content(prompt)
        text = response.text.strip().lower()
        
        # Parse selected tools from response
        available_tools = ["read_engineering_report", "read_findings", "read_source_code", "read_previous_analyses"]
        for t in available_tools:
            if t in text:
                selected_tools.append(t)
                
        # If "none" or no matches, check if we need report by default for overall context
        if not selected_tools or "none" in text:
            selected_tools = []
    except Exception as e:
        # Graceful fallback: select main tools on API error
        selected_tools = ["read_engineering_report", "read_findings"]
        
    return {"selected_tools": selected_tools}


def tool_execution_node(state: EngineeringCoachState) -> Dict[str, Any]:
    """
    Tool Execution Node: Invokes selected tools and updates state.
    """
    selected_tools = state.get("selected_tools") or []
    tool_outputs = state.get("tool_outputs") or {}
    
    # Map names to tool helper implementations
    tool_map = {
        "read_engineering_report": read_engineering_report,
        "read_findings": read_findings,
        "read_source_code": read_source_code,
        "read_previous_analyses": read_previous_analyses
    }
    
    # Always include report as base context if nothing selected
    if not selected_tools:
        selected_tools = ["read_engineering_report"]
        
    for t_name in selected_tools:
        if t_name in tool_map:
            try:
                tool_outputs[t_name] = tool_map[t_name](state)
            except Exception as e:
                tool_outputs[t_name] = f"Error reading resource in tool {t_name}: {str(e)}"
                
    return {"tool_outputs": tool_outputs}


def reasoning_node(state: EngineeringCoachState) -> Dict[str, Any]:
    """
    Gemini Reasoning Node: Consolidates state resources and answers user question.
    """
    model = get_gemini_client()
    if not model:
        return {
            "ai_response": (
                "# Overall Assessment\n"
                "The AI Engineering Coach is currently offline.\n\n"
                "### Next Steps\n"
                "Please configure the `GEMINI_API_KEY` environment variable on the server to enable AI reviews."
            )
        }
        
    question = state.get("user_question", "")
    history = state.get("conversation_history") or []
    tool_outputs = state.get("tool_outputs") or {}
    
    # Compile tool contents
    formatted_context = []
    for t_name, content in tool_outputs.items():
        formatted_context.append(content)
    context_str = "\n\n".join(formatted_context)
    
    # Build prompt content with context and question
    history_lines = []
    for msg in history:
        role = "Student" if msg.get("role") == "user" else "Coach"
        history_lines.append(f"{role}: {msg.get('content')}")
    history_str = "\n".join(history_lines)
    
    prompt = f"""
{SYSTEM_PROMPT}

=== Analysis Context ===
{context_str}

=== Chat History ===
{history_str}

Student Question: {question}

Provide your structured Markdown advice matching the required headers.
"""
    
    try:
        # Execute Gemini API request with a structured configuration
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.2
            )
        )
        ai_response = response.text
    except Exception as e:
        err_msg = str(e).lower()
        if "quota" in err_msg or "429" in err_msg:
            ai_response = (
                "# Overall Assessment\n"
                "The AI Coach is currently receiving a high volume of requests.\n\n"
                "### Next Steps\n"
                "Please wait a few seconds and try resubmitting your question."
            )
        elif "timeout" in err_msg:
            ai_response = (
                "# Overall Assessment\n"
                "The connection to the AI reasoning engine timed out.\n\n"
                "### Next Steps\n"
                "Please check your server internet connection and try again."
            )
        else:
            ai_response = (
                "# Overall Assessment\n"
                "An unexpected error occurred while communicating with the AI Mentor.\n\n"
                "### Next Steps\n"
                f"Detail: {str(e)}"
            )
            
    return {"ai_response": ai_response}


def build_coach_graph() -> StateGraph:
    """
    Compiles the LangGraph Orchestrator structure.
    """
    builder = StateGraph(EngineeringCoachState)
    
    # Define Nodes
    builder.add_node("planner", planner_node)
    builder.add_node("tool_execution", tool_execution_node)
    builder.add_node("reasoning", reasoning_node)
    
    # Define Edges
    builder.set_entry_point("planner")
    
    builder.add_edge("planner", "tool_execution")
    builder.add_edge("tool_execution", "reasoning")
    builder.add_edge("reasoning", END)
    
    return builder.compile()
