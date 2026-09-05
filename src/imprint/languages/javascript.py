"""IMPRINT-1 JavaScript language adapter."""

from __future__ import annotations
import re
from .base import BaseLanguageAdapter, Capability, FingerprintFeatureRaw

_LINE_COMMENT = re.compile(r"//(.*)$", re.MULTILINE)
_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_IMPORT = re.compile(r"""(?:import\s+.*?from\s+['"]([^'"]+)['"]|require\s*\(\s*['"]([^'"]+)['"]\s*\))""", re.MULTILINE)
_FUNC = re.compile(r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)|[^=])\s*=>)", re.MULTILINE)


class JavaScriptAdapter(BaseLanguageAdapter):
    @property
    def language_id(self) -> str:
        return "javascript"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".js", ".mjs", ".cjs", ".jsx")

    @property
    def capabilities(self) -> frozenset[Capability]:
        return frozenset({
            Capability.LEXICAL_ANALYSIS, Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS, Capability.FUNCTION_DETECTION,
            Capability.MARKER_EXTRACTION, Capability.MARKER_INSERTION,
            Capability.FINGERPRINT_EXTRACTION,
        })

    def comment_prefix(self) -> str:
        return "//"

    def extract_comments(self, content: str) -> list[str]:
        comments = [m.group(1).strip() for m in _LINE_COMMENT.finditer(content)]
        comments += [m.group(0) for m in _BLOCK_COMMENT.finditer(content)]
        return comments

    def extract_imports(self, content: str) -> list[str]:
        return [m.group(1) or m.group(2) for m in _IMPORT.finditer(content)]

    def extract_functions(self, content: str) -> list[str]:
        return [m.group(1) or m.group(2) for m in _FUNC.finditer(content) if m.group(1) or m.group(2)]
