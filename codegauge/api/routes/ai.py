from __future__ import annotations

import logging
from fastapi import APIRouter, HTTPException, status

from api.schemas.response import Envelope
from services.ai.schemas import ReviewRequest, ReviewResponse
from services.ai.service import EngineeringCoachService
from domain.errors import NotFoundError, SubmissionNotReadyError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1/ai", tags=["ai"])


@router.post(
    "/review",
    response_model=Envelope[ReviewResponse],
    summary="Get engineering coaching review for a submission",
)
async def review_submission(body: ReviewRequest) -> Envelope[ReviewResponse]:
    """
    Query the AI Engineering Coach to explain, teach, and suggest refactoring
    advice based on CodeGauge's deterministic analysis.
    """
    service = EngineeringCoachService()
    try:
        result = await service.review_submission(
            submission_id=body.submission_id,
            user_question=body.user_question,
            conversation_history=body.conversation_history
        )
        return Envelope.ok(
            ReviewResponse(
                success=result["success"],
                answer=result["answer"],
                timestamp=result["timestamp"]
            )
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except SubmissionNotReadyError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to compile AI coach response: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The AI Engineering Coach encountered an internal server error."
        )
