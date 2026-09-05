"""Unit tests verifying diagnostic failure ownership (Step 5).

Tests the 4 fundamental diagnostic failure owners:
- Test A: Project syntax error -> UNPROCESSABLE, owner=PROJECT, reason=PARSER_ERROR
- Test B: Unsupported language -> UNSUPPORTED, owner=COMPATIBILITY, reason=NO_ADAPTER
- Test C: Forced IMPRINT adapter crash -> UNPROCESSABLE, owner=IMPRINT, reason=ADAPTER_CRASH
- Test D: Policy exclusion -> POLICY_EXCLUDED, owner=POLICY, reason=POLICY_EXCLUDED
"""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from imprint.diagnostics.classifier import FileClassifier
from imprint.diagnostics.doctor import ProjectDoctor
from imprint.diagnostics.models import (
    CapabilityLevel,
    DiagnosticOwner,
    FileDiagnosticRecord,
    FileDisposition,
    PreflightReport,
)
from imprint.diagnostics.reason_codes import ReasonCode
from imprint.languages.base import BaseLanguageAdapter, ParseResult, ParseStatus
from imprint.languages.registry import LanguageRegistry


def _build_preflight_report(project_root: Path, records: list[FileDiagnosticRecord]) -> PreflightReport:
    total = len(records)
    imprinted = sum(1 for r in records if r.disposition == FileDisposition.IMPRINTED)
    eligible = sum(1 for r in records if r.disposition in (FileDisposition.IMPRINTED, FileDisposition.UNPROCESSABLE))
    unsupported = sum(1 for r in records if r.disposition == FileDisposition.UNSUPPORTED)
    unprocessable = sum(1 for r in records if r.disposition == FileDisposition.UNPROCESSABLE)
    excluded = sum(1 for r in records if r.disposition == FileDisposition.POLICY_EXCLUDED)
    metadata_only = sum(1 for r in records if r.disposition == FileDisposition.METADATA_ONLY)
    ambiguous = sum(1 for r in records if r.disposition == FileDisposition.AMBIGUOUS)

    return PreflightReport(
        project_root=str(project_root),
        project_name=project_root.name,
        timestamp="2026-09-06T00:00:00Z",
        total_discovered=total,
        eligible_count=eligible,
        imprinted_count=imprinted,
        metadata_only_count=metadata_only,
        excluded_count=excluded,
        unsupported_count=unsupported,
        unprocessable_count=unprocessable,
        ambiguous_count=ambiguous,
        discovery_coverage=1.0 if total == 0 else (imprinted / total),
        eligible_coverage=1.0 if eligible == 0 else (imprinted / eligible),
        full_coverage=1.0,
        language_breakdown={},
        diagnostics=records,
        warnings=[],
        compatibility_status="fully_compatible" if unprocessable == 0 else "incompatible",
    )


def test_failure_ownership_test_a_project_syntax_error(tmp_path: Path):
    """Test A: Project syntax error -> UNPROCESSABLE, owner=PROJECT, reason=PARSER_ERROR."""
    broken_file = tmp_path / "syntax_error.py"
    broken_file.write_text("def broken_func(\n    print('unclosed parenthesis')\n", encoding="utf-8")

    classifier = FileClassifier(project_root=tmp_path)
    record = classifier.classify("syntax_error.py")

    assert record.disposition == FileDisposition.UNPROCESSABLE
    assert record.owner == DiagnosticOwner.PROJECT
    assert record.reason_code == ReasonCode.PARSER_ERROR
    assert "syntax error" in record.message.lower()
    assert "syntax error" in record.effective_recommendation.lower()

    report = _build_preflight_report(tmp_path, [record])
    doctor = ProjectDoctor()
    doc_report = doctor.diagnose(report)

    assert doc_report.health_status == "PROJECT_ACTION_REQUIRED"
    assert doc_report.project_issues >= 1
    assert doc_report.imprint_bugs_suspected == 0
    assert any("syntax errors" in rc.lower() for rc in doc_report.root_cause_analysis)


def test_failure_ownership_test_b_unsupported_language(tmp_path: Path):
    """Test B: Unsupported language -> UNSUPPORTED, owner=COMPATIBILITY, reason=NO_ADAPTER."""
    rust_file = tmp_path / "main.rs"
    rust_file.write_text("fn main() { println!(\"Hello World\"); }\n", encoding="utf-8")

    classifier = FileClassifier(project_root=tmp_path)
    record = classifier.classify("main.rs")

    assert record.disposition == FileDisposition.UNSUPPORTED
    assert record.owner == DiagnosticOwner.COMPATIBILITY
    assert record.reason_code == ReasonCode.NO_ADAPTER
    assert record.language_id == "rust"
    assert "adapter" in record.effective_recommendation.lower()

    report = _build_preflight_report(tmp_path, [record])
    doctor = ProjectDoctor()
    doc_report = doctor.diagnose(report)

    assert doc_report.compatibility_gaps >= 1
    assert doc_report.unsupported_files >= 1
    assert doc_report.imprint_bugs_suspected == 0
    assert any("without tier-1 adapters" in rc.lower() for rc in doc_report.root_cause_analysis)


def test_failure_ownership_test_c_forced_imprint_adapter_crash(tmp_path: Path):
    """Test C: Forced IMPRINT internal crash -> UNPROCESSABLE, owner=IMPRINT, reason=ADAPTER_CRASH."""
    crash_file = tmp_path / "module.py"
    crash_file.write_text("x = 1\n", encoding="utf-8")

    # Create a custom registry with a crashing adapter
    class CrashingAdapter(BaseLanguageAdapter):
        @property
        def language_id(self) -> str:
            return "python"

        @property
        def file_extensions(self) -> tuple[str, ...]:
            return (".py",)

        def comment_prefix(self) -> str:
            return "#"

        def parse(self, content: str, file_path: str = "") -> ParseResult:
            raise RuntimeError("Synthetic internal AST recursion bug in IMPRINT engine")

        def extract_comments(self, content: str) -> list[str]:
            return []

        def extract_imports(self, content: str) -> list[str]:
            return []

        def extract_functions(self, content: str) -> list[str]:
            return []

        def extract_fingerprint_features(self, content: str):
            return []

    custom_registry = LanguageRegistry()
    custom_registry.register(CrashingAdapter())

    classifier = FileClassifier(project_root=tmp_path, registry=custom_registry)
    record = classifier.classify("module.py")

    assert record.disposition == FileDisposition.UNPROCESSABLE
    assert record.owner == DiagnosticOwner.IMPRINT
    assert record.reason_code in (ReasonCode.ADAPTER_CRASH, ReasonCode.PARSER_CRASH)
    assert "adapter crashed unexpectedly" in record.message.lower()
    assert "file an imprint issue" in record.effective_recommendation.lower()

    report = _build_preflight_report(tmp_path, [record])
    doctor = ProjectDoctor()
    doc_report = doctor.diagnose(report)

    assert doc_report.health_status == "IMPRINT_BUG_SUSPECTED"
    assert doc_report.imprint_bugs_suspected >= 1
    assert any("crashed while parsing" in rc.lower() or "crashed" in rc.lower() for rc in doc_report.root_cause_analysis)
    assert any("file an imprint issue" in r.lower() for r in doc_report.recommendations)


def test_failure_ownership_test_d_policy_exclusion(tmp_path: Path):
    """Test D: Policy exclusion -> POLICY_EXCLUDED, owner=POLICY, reason=POLICY_EXCLUDED."""
    excluded_file = tmp_path / "secret.env"
    excluded_file.write_text("API_KEY=12345\n", encoding="utf-8")

    classifier = FileClassifier(project_root=tmp_path, exclusions=["*.env"])
    record = classifier.classify("secret.env")

    assert record.disposition == FileDisposition.POLICY_EXCLUDED
    assert record.owner == DiagnosticOwner.POLICY
    assert record.reason_code == ReasonCode.POLICY_EXCLUDED
    assert "policy" in record.message.lower()
    assert "exclusion" in record.effective_recommendation.lower()

    report = _build_preflight_report(tmp_path, [record])
    doctor = ProjectDoctor()
    doc_report = doctor.diagnose(report)

    assert doc_report.policy_exclusions >= 1
    assert doc_report.imprint_bugs_suspected == 0
