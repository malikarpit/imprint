"""IMPRINT-1 CSS language adapter."""

from __future__ import annotations
import re
from .base import BaseLanguageAdapter, Capability

_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_IMPORT = re.compile(r'@import\s+(?:url\s*\(\s*)?["\']([^"\']+)["\']', re.MULTILINE)


class CssAdapter(BaseLanguageAdapter):
    @property
    def language_id(self) -> str:
        return "css"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".css", ".scss", ".sass", ".less")

    @property
    def capabilities(self) -> frozenset[Capability]:
        return frozenset({
            Capability.LEXICAL_ANALYSIS, Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS, Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION, Capability.FINGERPRINT_EXTRACTION,
        })

    def comment_prefix(self) -> str:
        return "/*"

    def extract_comments(self, content: str) -> list[str]:
        return [m.group(0) for m in _COMMENT.finditer(content)]

    def extract_imports(self, content: str) -> list[str]:
        return [m.group(1) for m in _IMPORT.finditer(content)]

    def extract_functions(self, content: str) -> list[str]:
        return []
