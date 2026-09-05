"""IMPRINT-1 language adapter registry.

Maps file extensions to adapters with auto-discovery.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .base import LanguageAdapter


class LanguageRegistry:
    """Registry mapping file extensions and MIME types to language adapters."""

    def __init__(self) -> None:
        self._by_extension: dict[str, LanguageAdapter] = {}
        self._by_id: dict[str, LanguageAdapter] = {}

    def register(self, adapter: LanguageAdapter) -> None:
        """Register a language adapter."""
        self._by_id[adapter.language_id] = adapter
        for ext in adapter.file_extensions:
            self._by_extension[ext.lower()] = adapter

    def get_by_extension(self, ext: str) -> Optional[LanguageAdapter]:
        """Lookup adapter by file extension (e.g. '.py')."""
        return self._by_extension.get(ext.lower())

    def get_by_file(self, file_path: str) -> Optional[LanguageAdapter]:
        """Lookup adapter by file path."""
        ext = Path(file_path).suffix.lower()
        return self.get_by_extension(ext)

    def get_by_id(self, language_id: str) -> Optional[LanguageAdapter]:
        """Lookup adapter by language ID."""
        return self._by_id.get(language_id)

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset(self._by_extension.keys())

    @property
    def supported_languages(self) -> frozenset[str]:
        return frozenset(self._by_id.keys())


# ---------------------------------------------------------------------------
# Global registry with lazy initialisation.
# ---------------------------------------------------------------------------

_global_registry: Optional[LanguageRegistry] = None


def get_registry() -> LanguageRegistry:
    """Return the global language registry, creating and populating it on first use."""
    global _global_registry
    if _global_registry is None:
        _global_registry = LanguageRegistry()
        _register_defaults(_global_registry)
    return _global_registry


def _register_defaults(registry: LanguageRegistry) -> None:
    """Register all built-in Tier-1 adapters."""
    from .python import PythonAdapter
    from .c import CAdapter
    from .cpp import CppAdapter
    from .javascript import JavaScriptAdapter
    from .typescript import TypeScriptAdapter
    from .html import HtmlAdapter
    from .css import CssAdapter
    from .sql import SqlAdapter

    for cls in (
        PythonAdapter,
        CAdapter,
        CppAdapter,
        JavaScriptAdapter,
        TypeScriptAdapter,
        HtmlAdapter,
        CssAdapter,
        SqlAdapter,
    ):
        registry.register(cls())
