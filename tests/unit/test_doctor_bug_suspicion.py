"""Unit tests for ProjectDoctor triage engine and bug suspicion heuristics."""

import pytest
from imprint.diagnostics.doctor import ProjectDoctor
from imprint.diagnostics.models import (
    CapabilityLevel,
    DiagnosticOwner,
    FileDiagnosticRecord,
    FileDisposition,
    PreflightReport,
)
from imprint.diagnostics.reason_codes import ReasonCode


def _make_report(diagnostics: list[FileDiagnosticRecord]) -> PreflightReport:
    total = len(diagnostics)
    imprinted = sum(1 for d in diagnostics if d.disposition == FileDisposition.IMPRINTED)
    eligible = sum(1 for d in diagnostics if d.disposition in (FileDisposition.IMPRINTED, FileDisposition.UNPROCESSABLE))
    unsupported = sum(1 for d in diagnostics if d.disposition == FileDisposition.UNSUPPORTED)
    unprocessable = sum(1 for d in diagnostics if d.disposition == FileDisposition.UNPROCESSABLE)
    excluded = sum(1 for d in diagnostics if d.disposition == FileDisposition.POLICY_EXCLUDED)

    return PreflightReport(
        project_root="/test",
        project_name="test_proj",
        timestamp="2026-09-06T00:00:00Z",
        total_discovered=total,
        eligible_count=eligible,
        imprinted_count=imprinted,
        metadata_only_count=0,
        excluded_count=excluded,
        unsupported_count=unsupported,
        unprocessable_count=unprocessable,
        ambiguous_count=0,
        discovery_coverage=1.0 if total == 0 else (imprinted / total),
        eligible_coverage=1.0 if eligible == 0 else (imprinted / eligible),
        full_coverage=1.0,
        language_breakdown={},
        diagnostics=diagnostics,
        warnings=[],
        compatibility_status="fully_compatible" if unprocessable == 0 else "incompatible",
    )


def test_doctor_healthy():
    doctor = ProjectDoctor()
    rec = FileDiagnosticRecord(
        path="app.py",
        disposition=FileDisposition.IMPRINTED,
        owner=DiagnosticOwner.PROJECT,
        capability_level=CapabilityLevel.LEVEL_5_FULL_IMPRINT,
        language_id="python",
    )
    rep = _make_report([rec])
    doc = doctor.diagnose(rep)
    assert doc.health_status == "HEALTHY"
    assert doc.imprint_bugs_suspected == 0
    assert doc.project_issues == 0


def test_doctor_project_syntax_error():
    doctor = ProjectDoctor()
    rec_good = FileDiagnosticRecord(
        path="good.py",
        disposition=FileDisposition.IMPRINTED,
        owner=DiagnosticOwner.PROJECT,
        capability_level=CapabilityLevel.LEVEL_5_FULL_IMPRINT,
    )
    rec_bad = FileDiagnosticRecord(
        path="broken.py",
        disposition=FileDisposition.UNPROCESSABLE,
        owner=DiagnosticOwner.PROJECT,
        capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
        reason_code=ReasonCode.PARSER_ERROR,
        message="Syntax error on line 10",
    )
    rep = _make_report([rec_good, rec_bad])
    doc = doctor.diagnose(rep)
    assert doc.health_status == "PROJECT_ACTION_REQUIRED"
    assert doc.project_issues == 1
    assert doc.imprint_bugs_suspected == 0
    assert any("syntax errors" in rc.lower() for rc in doc.root_cause_analysis)


def test_doctor_imprint_bug_suspected():
    doctor = ProjectDoctor()
    rec_crash = FileDiagnosticRecord(
        path="crash.py",
        disposition=FileDisposition.UNPROCESSABLE,
        owner=DiagnosticOwner.IMPRINT,
        capability_level=CapabilityLevel.LEVEL_1_DISCOVERED,
        language_id="python",
        reason_code=ReasonCode.ADAPTER_CRASH,
        message="Adapter crashed unexpectedly with RecursionError",
    )
    rep = _make_report([rec_crash])
    doc = doctor.diagnose(rep)
    assert doc.health_status == "IMPRINT_BUG_SUSPECTED"
    assert doc.imprint_bugs_suspected == 1
    assert any("adapter 'python' crashed" in rc.lower() for rc in doc.root_cause_analysis)
    assert any("file an imprint issue" in r.lower() for r in doc.recommendations)
