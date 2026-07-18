"""
Submission domain types.
Pure Python dataclasses and enums. No imports from any other internal module.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class Language(str, Enum):
    PYTHON = "python"
    JAVA = "java"
    CPP = "cpp"


class SubmissionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Submission:
    """
    Represents a single code submission by a user.
    This is the domain object — not the DB row, not the HTTP request.
    """

    id: str
    language: Language
    source_code: str
    status: SubmissionStatus
    submitted_at: datetime
    source_hash: str  # SHA-256 hex digest of source_code
    filename: str | None = None
    display_name: str | None = None

    @classmethod
    def create(
        cls,
        language: Language,
        source_code: str,
        source_hash: str,
        filename: str | None = None,
        display_name: str | None = None,
    ) -> "Submission":
        """Factory method that generates a new submission with a fresh UUID and timestamp."""
        if not filename:
            if language == Language.PYTHON:
                filename = "workspace.py"
            elif language == Language.JAVA:
                filename = "workspace.java"
            elif language == Language.CPP:
                filename = "workspace.cpp"

        return cls(
            id=str(uuid.uuid4()),
            language=language,
            source_code=source_code,
            status=SubmissionStatus.PENDING,
            submitted_at=datetime.now(tz=timezone.utc),
            source_hash=source_hash,
            filename=filename,
            display_name=display_name,
        )
