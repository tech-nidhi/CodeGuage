"""
Results route.

GET /v1/submissions/{submission_id}/results — fetch full analysis result
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from api.dependencies import get_results_repo, get_submissions_repo
from api.schemas.response import (
    AnalysisResultData,
    Envelope,
    analysis_result_to_data,
)
from domain.errors import NotFoundError, SubmissionNotReadyError
from domain.submission import SubmissionStatus
from repository.results_repo import ResultsRepository
from repository.submissions_repo import SubmissionsRepository

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1/submissions", tags=["results"])


@router.get(
    "/{submission_id}/results",
    response_model=Envelope[AnalysisResultData],
    summary="Get full analysis result for a submission",
)
def get_results(
    submission_id: str,
    submissions_repo: SubmissionsRepository = Depends(get_submissions_repo),
    results_repo: ResultsRepository = Depends(get_results_repo),
) -> Envelope[AnalysisResultData]:
    """
    Return the full analysis result for a completed submission,
    including the overall score, per-metric scores, and all findings.

    - 404 if the submission does not exist.
    - 409 if the submission is still pending (analysis not yet complete).
    - 422 if the submission failed due to a parse error (result still returned
      with parse_success=False so the client can show the error message).
    """
    submission = submissions_repo.get_by_id(submission_id)

    if submission.status == SubmissionStatus.PENDING:
        raise SubmissionNotReadyError(submission_id=submission_id)

    # Both COMPLETED and FAILED submissions have a persisted result
    result = results_repo.get_by_submission_id(submission_id)
    return Envelope.ok(analysis_result_to_data(result, submission=submission))
