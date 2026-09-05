"""IMPRINT-1 language adapter base protocol.

Source: LANGUAGE-ADAPTER-SPEC.md, Docs/Language Adapter Architecture/src/imprint/languages/base.py.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional, Protocol, Sequence, runtime_checkable


class Capability(str, Enum):
    """Language adapter capabilities."""

    LEXICAL_ANALYSIS = "lexical_analysis"
    COMMENT_EXTRACTION = "comment_extraction"
    IMPORT_ANALYSIS = "import_analysis"
    FUNCTION_DETECTION = "function_detection"
    CLASS_DETECTION = "class_detection"
    AST_ANALYSIS = "ast_analysis"
    MARKER_EXTRACTION = "marker_extraction"
    MARKER_INSERTION = "marker_insertion"
    STYLE_ANALYSIS = "style_analysis"
    STRUCTURE_ANALYSIS = "structure_analysis"
    NORMALISATION = "normalisation"
    FINGERPRINT_EXTRACTION = "fingerprint_extraction"


class ParseStatus(str, Enum):
    """Parse outcome status."""

    VALID = "valid"
    PARTIAL = "partial"
    INVALID = "invalid"
    UNSUPPORTED = "unsupported"
    RESOURCE_LIMIT = "resource_limit"


@dataclass(frozen=True)
class SourceRange:
    """Precise source location tracking."""

    start_line: int
    start_col: int = 0
    end_line: Optional[int] = None
    end_col: Optional[int] = None


@dataclass(frozen=True)
class ParseResult:
    """Result of parsing a source file."""

    status: ParseStatus
    language_id: str
    file_path: str
    tokens: Optional[list[Any]] = None
    comments: list[str] = field(default_factory=list)
    functions: list[str] = field(default_factory=list)
    classes: list[str] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class FingerprintFeatureRaw:
    """A raw extracted fingerprint feature from a language adapter."""

    feature_id: str
    family: str  # lexical, stylistic, structural, etc.
    value: Any
    sample_size: int = 1


@runtime_checkable
class LanguageAdapter(Protocol):
    """Protocol for language-specific analysis adapters.

    Adapters must never execute analysed source code (ADAPTER-SECURITY.md §2).
    Resource controls on file size, parse time, AST depth (§3).
    """

    @property
    def language_id(self) -> str:
        ...

    @property
    def file_extensions(self) -> tuple[str, ...]:
        ...

    @property
    def capabilities(self) -> frozenset[Capability]:
        ...

    def parse(self, content: str, file_path: str) -> ParseResult:
        ...

    def extract_comments(self, content: str) -> list[str]:
        ...

    def extract_imports(self, content: str) -> list[str]:
        ...

    def extract_functions(self, content: str) -> list[str]:
        ...

    def comment_prefix(self) -> str:
        ...

    def extract_fingerprint_features(self, content: str) -> list[FingerprintFeatureRaw]:
        ...


# ---------------------------------------------------------------------------
# Base implementation with shared logic.
# ---------------------------------------------------------------------------

class BaseLanguageAdapter(ABC):
    """Shared base for language adapters with common analysis utilities."""

    # Resource limits (ADAPTER-SECURITY.md §3).
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    MAX_LINES = 500_000

    @property
    @abstractmethod
    def language_id(self) -> str:
        ...

    @property
    @abstractmethod
    def file_extensions(self) -> tuple[str, ...]:
        ...

    @property
    def capabilities(self) -> frozenset[Capability]:
        return frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
        })

    @abstractmethod
    def comment_prefix(self) -> str:
        ...

    def _check_limits(self, content: str, file_path: str) -> Optional[ParseResult]:
        """Return a RESOURCE_LIMIT result if content exceeds limits."""
        if len(content.encode("utf-8", errors="replace")) > self.MAX_FILE_SIZE:
            return ParseResult(
                status=ParseStatus.RESOURCE_LIMIT,
                language_id=self.language_id,
                file_path=file_path,
                errors=[f"File exceeds {self.MAX_FILE_SIZE} bytes."],
            )
        if content.count("\n") > self.MAX_LINES:
            return ParseResult(
                status=ParseStatus.RESOURCE_LIMIT,
                language_id=self.language_id,
                file_path=file_path,
                errors=[f"File exceeds {self.MAX_LINES} lines."],
            )
        return None

    def parse(self, content: str, file_path: str) -> ParseResult:
        limit = self._check_limits(content, file_path)
        if limit:
            return limit
        return ParseResult(
            status=ParseStatus.VALID,
            language_id=self.language_id,
            file_path=file_path,
            comments=self.extract_comments(content),
            functions=self.extract_functions(content),
            imports=self.extract_imports(content),
        )

    def extract_comments(self, content: str) -> list[str]:
        return []

    def extract_imports(self, content: str) -> list[str]:
        return []

    def extract_functions(self, content: str) -> list[str]:
        return []

    def extract_fingerprint_features(self, content: str) -> list[FingerprintFeatureRaw]:
        """Default: extract basic stylistic features."""
        features: list[FingerprintFeatureRaw] = []
        lines = content.splitlines()
        if not lines:
            return features

        # Line length distribution.
        lengths = [len(line) for line in lines]
        avg_len = sum(lengths) / len(lengths) if lengths else 0
        features.append(FingerprintFeatureRaw(
            feature_id="avg_line_length",
            family="stylistic",
            value=round(avg_len, 2),
            sample_size=len(lines),
        ))

        # Indent analysis.
        indent_chars: dict[str, int] = {"space": 0, "tab": 0}
        for line in lines:
            if line.startswith("\t"):
                indent_chars["tab"] += 1
            elif line.startswith("  "):
                indent_chars["space"] += 1
        features.append(FingerprintFeatureRaw(
            feature_id="indent_style",
            family="stylistic",
            value=indent_chars,
            sample_size=len(lines),
        ))

        # Blank line ratio.
        blank_count = sum(1 for line in lines if not line.strip())
        features.append(FingerprintFeatureRaw(
            feature_id="blank_line_ratio",
            family="stylistic",
            value=round(blank_count / len(lines), 4) if lines else 0,
            sample_size=len(lines),
        ))

        return features
