from __future__ import annotations

from abc import ABC, abstractmethod

from engine.ast_parser.ir import IntermediateRepresentation


class BaseParser(ABC):
    """Abstract base class for all language-specific AST parsers."""

    @abstractmethod
    def parse(self, source_code: str) -> IntermediateRepresentation:
        """Parse raw source code into the Common Intermediate Representation."""
        pass
