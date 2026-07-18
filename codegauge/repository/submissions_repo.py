"""
SubmissionsRepository — all reads and writes for the submissions table.

Rules:
- No SQL outside this module.
- All methods accept and return domain types, not SQLAlchemy row objects.
- The engine is injected so this module is testable with a test database.
"""
from __future__ import annotations

import hashlib
import logging

from sqlalchemy import select, update
from sqlalchemy.engine import Engine

from domain.errors import NotFoundError
from domain.submission import Language, Submission, SubmissionStatus
from repository.models import submissions

logger = logging.getLogger(__name__)


class SubmissionsRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------

    def save(self, submission: Submission) -> None:
        """Persist a new submission record."""
        with self._engine.begin() as conn:
            conn.execute(
                submissions.insert().values(
                    id=submission.id,
                    language=submission.language.value,
                    source_code=submission.source_code,
                    submitted_at=submission.submitted_at,
                    source_hash=submission.source_hash,
                    status=submission.status.value,
                    filename=submission.filename,
                    display_name=submission.display_name,
                )
            )
        logger.debug("submission saved", extra={"submission_id": submission.id})

    def update_status(self, submission_id: str, status: SubmissionStatus) -> None:
        """Flip the status field of an existing submission."""
        with self._engine.begin() as conn:
            conn.execute(
                update(submissions)
                .where(submissions.c.id == submission_id)
                .values(status=status.value)
            )
        logger.debug(
            "submission status updated",
            extra={"submission_id": submission_id, "status": status.value},
        )

    def update_display_name(self, submission_id: str, display_name: str | None) -> None:
        """Update the display name of a submission."""
        with self._engine.begin() as conn:
            conn.execute(
                update(submissions)
                .where(submissions.c.id == submission_id)
                .values(display_name=display_name)
            )
        logger.debug(
            "submission display_name updated",
            extra={"submission_id": submission_id, "display_name": display_name},
        )

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_by_id(self, submission_id: str) -> Submission:
        """
        Fetch a submission by its UUID.

        Raises:
            NotFoundError: if no submission with that ID exists.
        """
        with self._engine.connect() as conn:
            row = conn.execute(
                select(submissions).where(submissions.c.id == submission_id)
            ).fetchone()

        if row is None:
            raise NotFoundError(resource="Submission", resource_id=submission_id)

        return _row_to_submission(row)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _row_to_submission(row) -> Submission:
    return Submission(
        id=str(row.id),
        language=Language(row.language),
        source_code=row.source_code,
        status=SubmissionStatus(row.status),
        submitted_at=row.submitted_at,
        source_hash=row.source_hash,
        filename=row.filename if hasattr(row, 'filename') else None,
        display_name=row.display_name if hasattr(row, 'display_name') else None,
    )


def compute_hash(source_code: str) -> str:
    """SHA-256 hex digest of the source code string."""
    return hashlib.sha256(source_code.encode("utf-8")).hexdigest()
