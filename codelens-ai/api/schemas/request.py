"""
Inbound request schemas — Pydantic models for validating HTTP request bodies.
"""
from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

from config.settings import settings
from domain.submission import Language


class SubmissionRequest(BaseModel):
    language: Language = Field(
        ...,
        description="Programming language of the submitted code.",
        examples=["python", "java", "cpp"],
    )
    source_code: str | None = Field(
        default=None,
        description="Raw source code to analyze.",
    )
    code: str | None = Field(
        default=None,
        description="Raw source code to analyze (alias).",
    )

    @model_validator(mode="after")
    def resolve_source_code(self) -> SubmissionRequest:
        # If neither key was provided
        if not self.source_code and not self.code:
            raise ValueError("Either 'source_code' or 'code' must be provided.")
        
        # Coalesce code to source_code
        if not self.source_code:
            self.source_code = self.code
            
        # Perform length check
        if len(self.source_code) > settings.max_code_length:
            raise ValueError(
                f"source_code exceeds maximum allowed length of {settings.max_code_length} characters "
                f"(submitted: {len(self.source_code)})."
            )
        return self


class RenameSubmissionRequest(BaseModel):
    display_name: str = Field(
        ...,
        description="The new display name for the submission."
    )

    @model_validator(mode="after")
    def validate_name(self) -> RenameSubmissionRequest:
        self.display_name = self.display_name.strip()
        if not self.display_name:
            raise ValueError("Display name cannot be empty.")
        if len(self.display_name) > 80:
            raise ValueError("Display name cannot exceed 80 characters.")
        return self
