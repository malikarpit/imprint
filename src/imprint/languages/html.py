"""IMPRINT-1 HTML language adapter."""

from __future__ import annotations
import re
from .base import BaseLanguageAdapter, Capability

_COMMENT = re.compile(r"<!--(.*?)-->", re.DOTALL)
_META = re.compile(r'<meta\s+[^>]*content\s*=\s*"([^"]*)"[^>]*/?\s*>', re.IGNORECASE)


class HtmlAdapter(BaseLanguageAdapter):
    @property
    def language_id(self) -> str:
        return "html"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".html", ".htm", ".xhtml")

    @property
    def capabilities(self) -> frozenset[Capability]:
        return frozenset({
            Capability.LEXICAL_ANALYSIS, Capability.COMMENT_EXTRACTION,
            Capability.MARKER_EXTRACTION, Capability.MARKER_INSERTION,
            Capability.FINGERPRINT_EXTRACTION,
        })

    def comment_prefix(self) -> str:
        return "<!--"

    def extract_comments(self, content: str) -> list[str]:
        return [m.group(1).strip() for m in _COMMENT.finditer(content)]

    def extract_imports(self, content: str) -> list[str]:
        return []

    def extract_functions(self, content: str) -> list[str]:
        return []
