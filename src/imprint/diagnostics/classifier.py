"""IMPRINT-1 file disposition and diagnostic classifier.

Source: DIAGNOSTICS-SPEC.md §4–§7; PREFLIGHT-SPEC.md §3–§5.
Classifies every discovered file in a project tree into one of six explicit
dispositions, enforcing the Zero Silent Omissions rule.
"""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Optional, Sequence

from imprint.languages.base import ParseStatus
from imprint.languages.registry import LanguageRegistry, get_registry
from imprint.utils.paths import default_exclusions
from .models import (
    CapabilityLevel,
    DiagnosticOwner,
    FileDiagnosticRecord,
    FileDisposition,
)
from .reason_codes import ReasonCode

# Resource limits per VERIFICATION-SPEC.md §38
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB

# Metadata / documentation / config formats (Level 2: digest / metadata covered)
METADATA_EXTENSIONS: frozenset[str] = frozenset({
    # Documentation
    ".md", ".markdown", ".mdown", ".mkdn", ".rst", ".txt", ".adoc", ".asciidoc",
    # Config & data
    ".json", ".json5", ".jsonc", ".yaml", ".yml", ".toml", ".xml", ".csv", ".tsv",
    ".ini", ".cfg", ".conf", ".properties", ".env.example", ".plist",
})

METADATA_FILENAMES: frozenset[str] = frozenset({
    "license", "license.txt", "license.md", "licence",
    "copying", "notice", "authors", "contributors",
    "readme", "readme.txt", "readme.md", "changelog", "changelog.md",
    "dockerfile", "makefile", "gemfile", "rakefile", "procfile",
})

# Common binary file extensions (Level 1: unsupported binary)
BINARY_EXTENSIONS: frozenset[str] = frozenset({
    # Images & media
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svgz", ".webp", ".bmp", ".tiff",
    ".mp3", ".mp4", ".mov", ".avi", ".wav", ".flac", ".ogg",
    # Compiled & native binaries
    ".exe", ".dll", ".so", ".dylib", ".bin", ".o", ".a", ".obj", ".wasm",
    ".pyc", ".pyo", ".class",
    # Archives & compressed
    ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar",
    # Documents & fonts
    ".pdf", ".ttf", ".otf", ".woff", ".woff2", ".eot",
    # Databases
    ".db", ".sqlite", ".sqlite3",
})

# Known source languages that currently do not have a built-in Tier-1 adapter
KNOWN_EXTERNAL_LANGUAGES: dict[str, str] = {
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".scala": "Scala",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".lua": "Lua",
    ".pl": "Perl",
    ".pm": "Perl",
    ".r": "R",
    ".dart": "Dart",
    ".cs": "C#",
    ".fs": "F#",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".erl": "Erlang",
    ".clj": "Clojure",
    ".zig": "Zig",
    ".nim": "Nim",
}


class FileClassifier:
    """Classifies files in a project tree into explicit dispositions and capability tiers."""

    def __init__(
        self,
        project_root: Path,
        exclusions: Optional[Sequence[str]] = None,
        registry: Optional[LanguageRegistry] = None,
    ) -> None:
        self.project_root = project_root.resolve()
        self.exclusions = list(exclusions) if exclusions is not None else list(default_exclusions())
        self.registry = registry or get_registry()

    def is_excluded(self, rel_path: str) -> bool:
        """Check if relative path matches any exclusion pattern."""
        normalised = rel_path.replace("\\", "/")
        parts = normalised.split("/")
        for pattern in self.exclusions:
            clean = pattern.rstrip("/")
            if clean in parts:
                return True
            if fnmatch.fnmatch(normalised, pattern):
                return True
            if fnmatch.fnmatch(parts[-1], pattern):
                return True
        return False

    def classify(self, path: Path | str) -> FileDiagnosticRecord:
        """Assign an explicit disposition and capability level to a single file.

        Enforces the 7-stage diagnostic decision tree.
        """
        if isinstance(path, str):
            raw_path = self.project_root / path
            rel_str = path.replace("\\", "/")
        else:
            raw_path = path
            try:
                rel_str = str(raw_path.relative_to(self.project_root)).replace("\\", "/")
            except ValueError:
                rel_str = str(path).replace("\\", "/")

        # -------------------------------------------------------------------
        # Stage 1: Policy Exclusion Check
        # -------------------------------------------------------------------
        if self.is_excluded(rel_str):
            size = 0
            try:
                if raw_path.exists():
                    size = raw_path.stat().st_size
            except OSError:
                pass
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.POLICY_EXCLUDED,
                owner=DiagnosticOwner.POLICY,
                capability_level=CapabilityLevel.LEVEL_0_UNRECOGNIZED,
                file_type="excluded",
                size_bytes=size,
                reason_code=ReasonCode.POLICY_EXCLUDED,
                message=f"Excluded by project policy pattern.",
            )

        # -------------------------------------------------------------------
        # Stage 2: Symlink & Path Security Check
        # -------------------------------------------------------------------
        # Symlink check before resolve
        if raw_path.is_symlink():
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_0_UNRECOGNIZED,
                file_type="symlink",
                reason_code=ReasonCode.SYMLINK_REJECTED,
                message="Symlink rejected by IMPRINT security policy.",
            )

        full_path = raw_path.resolve()

        # Path traversal / escape check
        try:
            full_path.relative_to(self.project_root)
        except ValueError:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_0_UNRECOGNIZED,
                file_type="path_traversal",
                reason_code=ReasonCode.PATH_TRAVERSAL_REJECTED,
                message=f"Path escapes project root: {rel_str}",
            )

        # -------------------------------------------------------------------
        # Stage 3: Accessibility, Size & Encoding Check
        # -------------------------------------------------------------------
        try:
            stat = full_path.stat()
            size = stat.st_size
        except (OSError, PermissionError) as exc:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_0_UNRECOGNIZED,
                file_type="unreadable",
                reason_code=ReasonCode.PERMISSION_DENIED,
                message=f"Cannot access file: {exc}",
                details={"error": str(exc)},
            )

        ext = full_path.suffix.lower()
        basename = full_path.name.lower()

        # Zero-byte files
        if size == 0:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.METADATA_ONLY,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_2_METADATA_COVERED,
                file_type="empty",
                size_bytes=0,
                reason_code=ReasonCode.ZERO_BYTE_FILE,
                message="Empty file covered as metadata artifact.",
            )

        # File too large check
        if size > MAX_FILE_SIZE:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                file_type=ext.lstrip(".") or "large_file",
                size_bytes=size,
                reason_code=ReasonCode.FILE_TOO_LARGE,
                message=f"File exceeds maximum allowed size ({size} bytes > {MAX_FILE_SIZE} bytes).",
                details={"size_bytes": size, "max_bytes": MAX_FILE_SIZE},
            )

        # -------------------------------------------------------------------
        # Stage 4: Binary vs Text Inspection
        # -------------------------------------------------------------------
        if ext in BINARY_EXTENSIONS:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNSUPPORTED,
                owner=DiagnosticOwner.COMPATIBILITY,
                capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                file_type="binary",
                size_bytes=size,
                reason_code=ReasonCode.BINARY_UNSUPPORTED,
                message=f"Binary format '{ext}' is not supported for AST analysis.",
            )

        # Peek for null bytes to detect unlisted binary files
        try:
            with open(full_path, "rb") as bf:
                sample = bf.read(1024)
                if b"\x00" in sample:
                    return FileDiagnosticRecord(
                        path=rel_str,
                        disposition=FileDisposition.UNSUPPORTED,
                        owner=DiagnosticOwner.COMPATIBILITY,
                        capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                        file_type="binary",
                        size_bytes=size,
                        reason_code=ReasonCode.BINARY_UNSUPPORTED,
                        message="File contains binary null bytes and cannot be processed as text.",
                    )
        except OSError as exc:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_0_UNRECOGNIZED,
                file_type="unreadable",
                reason_code=ReasonCode.PERMISSION_DENIED,
                message=f"Read error during binary probe: {exc}",
            )

        # -------------------------------------------------------------------
        # Stage 5: Metadata / Config / Doc Formats
        # -------------------------------------------------------------------
        if ext in METADATA_EXTENSIONS or basename in METADATA_FILENAMES:
            fmt = ext.lstrip(".") if ext else basename
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.METADATA_ONLY,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_2_METADATA_COVERED,
                file_type=fmt,
                size_bytes=size,
                reason_code=ReasonCode.METADATA_ONLY_FORMAT,
                message=f"Structured format '{fmt}' covered by metadata and content digest.",
            )

        # -------------------------------------------------------------------
        # Stage 6: Source Language Identification & Adapter Resolution
        # -------------------------------------------------------------------
        adapter = self.registry.get_by_extension(ext) if ext else None

        # Check shebang for extensionless scripts
        if adapter is None and not ext:
            detected_lang = self._detect_shebang(full_path)
            if detected_lang:
                adapter = self.registry.get_by_id(detected_lang)
            if adapter is None:
                return FileDiagnosticRecord(
                    path=rel_str,
                    disposition=FileDisposition.AMBIGUOUS,
                    owner=DiagnosticOwner.PROJECT,
                    capability_level=CapabilityLevel.LEVEL_0_UNRECOGNIZED,
                    file_type="unknown",
                    size_bytes=size,
                    reason_code=ReasonCode.LANGUAGE_DETECTION_UNCERTAIN,
                    message="Extensionless file with undetermined language or missing shebang.",
                )

        if adapter is None:
            if ext in KNOWN_EXTERNAL_LANGUAGES:
                lang_name = KNOWN_EXTERNAL_LANGUAGES[ext]
                return FileDiagnosticRecord(
                    path=rel_str,
                    disposition=FileDisposition.UNSUPPORTED,
                    owner=DiagnosticOwner.COMPATIBILITY,
                    capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                    language_id=lang_name.lower(),
                    file_type=ext.lstrip("."),
                    size_bytes=size,
                    reason_code=ReasonCode.NO_ADAPTER,
                    message=f"Language '{lang_name}' is recognized, but no Tier-1 adapter is registered.",
                )
            else:
                return FileDiagnosticRecord(
                    path=rel_str,
                    disposition=FileDisposition.UNSUPPORTED,
                    owner=DiagnosticOwner.COMPATIBILITY,
                    capability_level=CapabilityLevel.LEVEL_0_UNRECOGNIZED,
                    file_type=ext.lstrip(".") or "unknown",
                    size_bytes=size,
                    reason_code=ReasonCode.UNSUPPORTED_EXTENSION,
                    message=f"Unsupported file extension '{ext}'.",
                )

        # -------------------------------------------------------------------
        # Stage 7: Source Code Reading & Parser Validation
        # -------------------------------------------------------------------
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError as exc:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                language_id=adapter.language_id,
                adapter_id=f"{adapter.language_id}_adapter",
                file_type=ext.lstrip("."),
                size_bytes=size,
                reason_code=ReasonCode.ENCODING_ERROR,
                message=f"Invalid UTF-8 encoding: {exc}",
                details={"error": str(exc)},
            )
        except OSError as exc:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                language_id=adapter.language_id,
                file_type=ext.lstrip("."),
                size_bytes=size,
                reason_code=ReasonCode.PERMISSION_DENIED,
                message=f"Failed to read file: {exc}",
            )

        # Parse with language adapter
        try:
            parse_res = adapter.parse(content, rel_str)
        except Exception as exc:
            # An unexpected adapter crash indicates an IMPRINT engine failure
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.IMPRINT,
                capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                language_id=adapter.language_id,
                adapter_id=f"{adapter.language_id}_adapter",
                file_type=ext.lstrip("."),
                size_bytes=size,
                reason_code=ReasonCode.ADAPTER_CRASH,
                message=f"Adapter crashed unexpectedly: {type(exc).__name__}: {exc}",
                details={"exception": type(exc).__name__, "message": str(exc)},
            )

        if parse_res.status == ParseStatus.INVALID or (
            parse_res.status == ParseStatus.PARTIAL and parse_res.errors
        ):
            error_msg = "; ".join(parse_res.errors) if parse_res.errors else "Syntax error."
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                language_id=adapter.language_id,
                adapter_id=f"{adapter.language_id}_adapter",
                file_type=ext.lstrip("."),
                size_bytes=size,
                reason_code=ReasonCode.PARSER_ERROR,
                message=f"Syntax error: {error_msg}",
                details={"errors": parse_res.errors},
            )

        if parse_res.status == ParseStatus.RESOURCE_LIMIT:
            return FileDiagnosticRecord(
                path=rel_str,
                disposition=FileDisposition.UNPROCESSABLE,
                owner=DiagnosticOwner.PROJECT,
                capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
                language_id=adapter.language_id,
                adapter_id=f"{adapter.language_id}_adapter",
                file_type=ext.lstrip("."),
                size_bytes=size,
                reason_code=ReasonCode.FILE_TOO_LARGE,
                message="File exceeded parser limits (file size or line limit).",
                details={"errors": parse_res.errors},
            )

        # Successfully parsed and ready for full imprinting
        return FileDiagnosticRecord(
            path=rel_str,
            disposition=FileDisposition.IMPRINTED,
            owner=DiagnosticOwner.PROJECT,
            capability_level=CapabilityLevel.LEVEL_5_FULL_IMPRINT,
            language_id=adapter.language_id,
            adapter_id=f"{adapter.language_id}_adapter",
            file_type=ext.lstrip("."),
            size_bytes=size,
            message=f"Eligible for full imprint as {adapter.language_id} source.",
        )

    def _detect_shebang(self, file_path: Path) -> Optional[str]:
        """Attempt to identify language from shebang line."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                first_line = f.readline()
                if first_line.startswith("#!"):
                    first_line_lower = first_line.lower()
                    if "python" in first_line_lower:
                        return "python"
                    if "node" in first_line_lower or "javascript" in first_line_lower:
                        return "javascript"
                    if "ts-node" in first_line_lower or "typescript" in first_line_lower:
                        return "typescript"
        except OSError:
            pass
        return None
