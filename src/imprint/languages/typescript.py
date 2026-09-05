"""IMPRINT-1 TypeScript language adapter — extends JavaScript."""

from __future__ import annotations
from .javascript import JavaScriptAdapter


class TypeScriptAdapter(JavaScriptAdapter):
    @property
    def language_id(self) -> str:
        return "typescript"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".ts", ".tsx", ".mts", ".cts")
