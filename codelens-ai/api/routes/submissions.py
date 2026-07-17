"""
Submissions routes.

POST /v1/submissions   — create a submission, run analysis, return 202
GET  /v1/submissions/{submission_id} — fetch submission status
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, status

from api.dependencies import get_results_repo, get_submissions_repo
from api.schemas.request import SubmissionRequest, RenameSubmissionRequest
from api.schemas.response import (
    AnalysisResultData,
    Envelope,
    SubmissionCreatedData,
    SubmissionData,
    analysis_result_to_data,
    submission_to_created,
    submission_to_data,
)
from domain.errors import NotFoundError, SubmissionNotReadyError
from domain.submission import Language, Submission, SubmissionStatus
from engine import pipeline
from repository.results_repo import ResultsRepository
from repository.submissions_repo import SubmissionsRepository, compute_hash

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1/submissions", tags=["submissions"])


@router.post(
    "",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=Envelope[SubmissionCreatedData],
    summary="Submit Python code for analysis",
)
def create_submission(
    body: SubmissionRequest,
    submissions_repo: SubmissionsRepository = Depends(get_submissions_repo),
    results_repo: ResultsRepository = Depends(get_results_repo),
) -> Envelope[SubmissionCreatedData]:
    """
    Accept a Python code submission, run the full analysis pipeline synchronously,
    and persist the result. Returns 202 with the submission ID and status.

    The 202 status reflects the forward-compatible async contract —
    clients should fetch results via GET /v1/submissions/{id}/results.
    """
    source_hash = compute_hash(body.source_code)

    submission = Submission.create(
        language=Language(body.language.value),
        source_code=body.source_code,
        source_hash=source_hash,
    )

    # Persist submission as pending
    submissions_repo.save(submission)
    logger.info("submission created", extra={"submission_id": submission.id})

    # Run the analysis pipeline (synchronous in Phase 1)
    analysis_result = pipeline.run(
        submission_id=submission.id,
        source_code=body.source_code,
        language=submission.language,
    )

    # Persist result
    results_repo.save(analysis_result)

    # Update submission status based on pipeline outcome
    final_status = (
        SubmissionStatus.COMPLETED
        if analysis_result.parse_success
        else SubmissionStatus.FAILED
    )
    submissions_repo.update_status(submission.id, final_status)
    submission.status = final_status

    return Envelope.ok(submission_to_created(submission))


@router.get(
    "/{submission_id}",
    response_model=Envelope[SubmissionData],
    summary="Get submission status",
)
def get_submission(
    submission_id: str,
    submissions_repo: SubmissionsRepository = Depends(get_submissions_repo),
) -> Envelope[SubmissionData]:
    """Fetch metadata and current status for a submission."""
    submission = submissions_repo.get_by_id(submission_id)
    return Envelope.ok(submission_to_data(submission))


@router.patch(
    "/{submission_id}",
    response_model=Envelope[SubmissionData],
    summary="Rename a submission",
)
def rename_submission(
    submission_id: str,
    body: RenameSubmissionRequest,
    submissions_repo: SubmissionsRepository = Depends(get_submissions_repo),
) -> Envelope[SubmissionData]:
    """Update the display name of a submission."""
    # Ensure submission exists
    sub = submissions_repo.get_by_id(submission_id)
    
    # Update in database
    submissions_repo.update_display_name(submission_id, body.display_name)
    
    # Reload and return
    sub.display_name = body.display_name
    return Envelope.ok(submission_to_data(sub))
