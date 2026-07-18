"""
Domain-level errors. These are business exceptions — not HTTP errors.
The API layer maps these to appropriate HTTP status codes.
No imports from any other internal module.
"""


class CodeLensError(Exception):
    """Base class for all CodeLens domain errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ParseError(CodeLensError):
    """Raised when submitted source code cannot be parsed into a valid AST."""

    def __init__(self, message: str, line: int | None = None, col: int | None = None) -> None:
        super().__init__(message)
        self.line = line
        self.col = col

    def __repr__(self) -> str:
        loc = f" (line {self.line}, col {self.col})" if self.line is not None else ""
        return f"ParseError({self.message!r}{loc})"


class AnalysisError(CodeLensError):
    """Raised when the analysis pipeline fails unexpectedly after a successful parse."""

    def __init__(self, message: str, analyzer: str | None = None) -> None:
        super().__init__(message)
        self.analyzer = analyzer

    def __repr__(self) -> str:
        ctx = f" [analyzer={self.analyzer}]" if self.analyzer else ""
        return f"AnalysisError({self.message!r}{ctx})"


class NotFoundError(CodeLensError):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str, resource_id: str) -> None:
        super().__init__(f"{resource} '{resource_id}' not found.")
        self.resource = resource
        self.resource_id = resource_id


class SubmissionNotReadyError(CodeLensError):
    """Raised when results are requested for a submission that is still pending."""

    def __init__(self, submission_id: str) -> None:
        super().__init__(f"Submission '{submission_id}' has not completed analysis yet.")
        self.submission_id = submission_id


class ValidationError(CodeLensError):
    """Raised when submitted input fails domain-level validation (not schema validation)."""


class LanguageNotSupportedError(CodeLensError):
    """Raised when a language is recognized but its analyzer is not yet implemented/active."""

    def __init__(self, language: str) -> None:
        super().__init__(f"{language.capitalize()} analysis is under development.")
        self.language = language
