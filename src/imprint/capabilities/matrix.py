"""IMPRINT-1 capability and support matrix.

Source: CAPABILITIES-SPEC.md §1–§5, LANGUAGE-ADAPTER-SPEC.md.
Defines language tiers, supported formats, and engine feature flags.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from imprint.languages.base import Capability


@dataclass(frozen=True)
class LanguageSupportEntry:
    """Specification of support for a programming language."""

    language_id: str
    display_name: str
    tier: int  # 1 = First-class built-in, 2 = Community/digest, 3 = Unsupported
    file_extensions: tuple[str, ...]
    capabilities: frozenset[Capability]
    comment_style: str
    ast_supported: bool
    markers_supported: bool
    fingerprint_supported: bool
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "language_id": self.language_id,
            "display_name": self.display_name,
            "tier": self.tier,
            "file_extensions": list(self.file_extensions),
            "capabilities": [c.value for c in sorted(self.capabilities, key=lambda c: c.value)],
            "comment_style": self.comment_style,
            "ast_supported": self.ast_supported,
            "markers_supported": self.markers_supported,
            "fingerprint_supported": self.fingerprint_supported,
            "notes": self.notes,
        }


# ---------------------------------------------------------------------------
# Tier-1 Built-in Languages (Fully Supported)
# ---------------------------------------------------------------------------
TIER_1_LANGUAGES: dict[str, LanguageSupportEntry] = {
    "python": LanguageSupportEntry(
        language_id="python",
        display_name="Python",
        tier=1,
        file_extensions=(".py", ".pyw", ".pyi"),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS,
            Capability.FUNCTION_DETECTION,
            Capability.CLASS_DETECTION,
            Capability.AST_ANALYSIS,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.STYLE_ANALYSIS,
            Capability.STRUCTURE_ANALYSIS,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="# comment",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="Full standard library ast parser with docstring and marker binding.",
    ),
    "c": LanguageSupportEntry(
        language_id="c",
        display_name="C",
        tier=1,
        file_extensions=(".c", ".h"),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS,
            Capability.FUNCTION_DETECTION,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.STYLE_ANALYSIS,
            Capability.STRUCTURE_ANALYSIS,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="/* comment */ or // comment",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="C89/C99/C11/C17 lexical and structural analysis with preprocessor awareness.",
    ),
    "cpp": LanguageSupportEntry(
        language_id="cpp",
        display_name="C++",
        tier=1,
        file_extensions=(".cpp", ".hpp", ".cc", ".hh", ".cxx", ".hxx"),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS,
            Capability.FUNCTION_DETECTION,
            Capability.CLASS_DETECTION,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.STYLE_ANALYSIS,
            Capability.STRUCTURE_ANALYSIS,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="/* comment */ or // comment",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="C++11 through C++20 structural parsing with template and namespace extraction.",
    ),
    "javascript": LanguageSupportEntry(
        language_id="javascript",
        display_name="JavaScript",
        tier=1,
        file_extensions=(".js", ".mjs", ".cjs", ".jsx"),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS,
            Capability.FUNCTION_DETECTION,
            Capability.CLASS_DETECTION,
            Capability.AST_ANALYSIS,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.STYLE_ANALYSIS,
            Capability.STRUCTURE_ANALYSIS,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="// comment or /* comment */",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="ECMAScript 2024+ and JSX parsing with ESM/CommonJS import extraction.",
    ),
    "typescript": LanguageSupportEntry(
        language_id="typescript",
        display_name="TypeScript",
        tier=1,
        file_extensions=(".ts", ".tsx", ".mts", ".cts"),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS,
            Capability.FUNCTION_DETECTION,
            Capability.CLASS_DETECTION,
            Capability.AST_ANALYSIS,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.STYLE_ANALYSIS,
            Capability.STRUCTURE_ANALYSIS,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="// comment or /* comment */",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="TypeScript type annotation erasure, interface extraction, and TSX support.",
    ),
    "html": LanguageSupportEntry(
        language_id="html",
        display_name="HTML",
        tier=1,
        file_extensions=(".html", ".htm", ".xhtml"),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.STRUCTURE_ANALYSIS,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="<!-- comment -->",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="HTML5 DOM tree parsing, embedded script/style detection, and comment marker injection.",
    ),
    "css": LanguageSupportEntry(
        language_id="css",
        display_name="CSS",
        tier=1,
        file_extensions=(".css", ".scss", ".sass", ".less"),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.STRUCTURE_ANALYSIS,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="/* comment */",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="CSS3 rule/selector parsing with at-rule and property structure extraction.",
    ),
    "sql": LanguageSupportEntry(
        language_id="sql",
        display_name="SQL",
        tier=1,
        file_extensions=(".sql",),
        capabilities=frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.STRUCTURE_ANALYSIS,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.NORMALISATION,
            Capability.FINGERPRINT_EXTRACTION,
        }),
        comment_style="-- comment or /* comment */",
        ast_supported=True,
        markers_supported=True,
        fingerprint_supported=True,
        notes="ANSI SQL and dialect-tolerant statement parsing (PostgreSQL, SQLite, MySQL).",
    ),
}

# ---------------------------------------------------------------------------
# Supported Formats (Metadata / Digest Coverage)
# ---------------------------------------------------------------------------
SUPPORTED_FORMATS: dict[str, str] = {
    "json": "JavaScript Object Notation data format (RFC 8259)",
    "yaml": "YAML Ain't Markup Language configuration format (1.2)",
    "toml": "Tom's Obvious Minimal Language configuration format",
    "xml": "Extensible Markup Language data/configuration format",
    "markdown": "CommonMark / GFM documentation format",
    "csv": "Comma-Separated Values tabular data",
    "ini": "Initialization/Configuration text format",
}
