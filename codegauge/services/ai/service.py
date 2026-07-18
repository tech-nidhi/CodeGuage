from __future__ import annotations

import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

from api.dependencies import get_submissions_repo, get_results_repo
from api.schemas.response import analysis_result_to_data
from domain.errors import NotFoundError, SubmissionNotReadyError
from domain.submission import SubmissionStatus
from services.ai.agent import EngineeringCoachAgent

logger = logging.getLogger(__name__)


class EngineeringCoachService:
    """
    Service layer coordinating repository data fetching and AI agent execution.
    """
    def __init__(self):
        self.agent = EngineeringCoachAgent()

    async def review_submission(
        self,
        submission_id: str,
        user_question: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Coordinates fetching submission details, building graph state, and invoking the agent.
        """
        if not user_question or not user_question.strip():
            raise ValueError("User question cannot be empty.")
            
        submissions_repo = get_submissions_repo()
        results_repo = get_results_repo()
        
        # 1. Fetch submission details
        submission = submissions_repo.get_by_id(submission_id)
        if not submission:
            raise NotFoundError(entity="Submission", entity_id=submission_id)
            
        # Ensure submission analysis is fully complete
        if submission.status == SubmissionStatus.PENDING:
            raise SubmissionNotReadyError(submission_id=submission_id)
            
        # 2. Fetch analysis report details
        result = results_repo.get_by_submission_id(submission_id)
        if not result:
            raise NotFoundError(entity="AnalysisResult", entity_id=submission_id)
            
        # 3. Model mapping & serialization
        report_data = analysis_result_to_data(result, submission=submission)
        report_dict = report_data.model_dump()
        
        # Flatten findings lists
        findings = []
        for metric in report_data.metrics:
            for f in metric.findings:
                findings.append({
                    "metric_name": metric.metric_name,
                    "type": f.type,
                    "severity": f.severity,
                    "message": f.message,
                    "line": f.line,
                    "symbol": f.symbol
                })
                
        history = conversation_history or []
        
        # 4. Invoke orchestrator agent
        logger.info(f"Invoking AI Engineering Coach for submission {submission_id}...")
        try:
            ai_response = self.agent.run(
                submission_id=submission_id,
                language=submission.language.value,
                source_code=submission.source_code,
                engineering_report=report_dict,
                findings=findings,
                user_question=user_question,
                conversation_history=history
            )
        except Exception as e:
            logger.error(f"Error in LangGraph execution: {str(e)}", exc_info=True)
            raise e
            
        return {
            "success": True,
            "answer": ai_response,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
