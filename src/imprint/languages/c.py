"""IMPRINT-1 C language adapter — regex-based comment/function extraction."""

from __future__ import annotations
import re
from .base import BaseLanguageAdapter, Capability, FingerprintFeatureRaw

_LINE_COMMENT = re.compile(r"//(.*)$", re.MULTILINE)
_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_INCLUDE = re.compile(r'^\s*#include\s+[<"]([^>"]+)[>"]', re.MULTILINE)
_FUNC = re.compile(r"^\s*(?:\w[\w\s\*]*?)\s+(\w+)\s*\([^)]*\)\s*\{", re.MULTILINE)


class CAdapter(BaseLanguageAdapter):
    @property
    def language_id(self) -> str:
        return "c"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".c", ".h")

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
        return [m.group(1) for m in _INCLUDE.finditer(content)]

    def extract_functions(self, content: str) -> list[str]:
        return [m.group(1) for m in _FUNC.finditer(content)]
