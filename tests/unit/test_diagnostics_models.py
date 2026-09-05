"""Unit tests for IMPRINT-1 diagnostics models and reason codes."""

import pytest
from imprint.diagnostics.models import (
    CapabilityLevel,
    DiagnosticOwner,
    DoctorReport,
    FileDiagnosticRecord,
    FileDisposition,
    PreflightReport,
)
from imprint.diagnostics.reason_codes import ReasonCode


def test_file_diagnostic_record_to_dict():
    rec = FileDiagnosticRecord(
        path="src/main.py",
        disposition=FileDisposition.IMPRINTED,
        owner=DiagnosticOwner.PROJECT,
        capability_level=CapabilityLevel.LEVEL_5_FULL_IMPRINT,
        language_id="python",
        adapter_id="python_adapter",
        file_type="py",
        size_bytes=1024,
        reason_code=None,
        message="Fully imprinted.",
    )
    d = rec.to_dict()
    assert d["path"] == "src/main.py"
    assert d["disposition"] == "imprinted"
    assert d["owner"] == "project"
    assert d["capability_level"] == 5
    assert d["language_id"] == "python"
    assert d["reason_code"] is None


def test_preflight_report_serialization():
    rep = PreflightReport(
        project_root="/test/project",
        project_name="test_proj",
        timestamp="2026-09-06T00:00:00Z",
        total_discovered=10,
        eligible_count=8,
        imprinted_count=8,
        metadata_only_count=2,
        excluded_count=0,
        unsupported_count=0,
        unprocessable_count=0,
        ambiguous_count=0,
        discovery_coverage=1.0,
        eligible_coverage=1.0,
        full_coverage=1.0,
        language_breakdown={"python": {"count": 8, "supported": True, "files": ["app.py"]}},
        diagnostics=[],
        warnings=[],
        compatibility_status="fully_compatible",
    )
    d = rep.to_dict()
    assert d["object_type"] == "imprint_preflight_report"
    assert d["summary"]["total_discovered"] == 10
    assert d["coverage"]["full_coverage"] == 1.0

    human = rep.to_human_report()
    assert "IMPRINT PREFLIGHT & COMPATIBILITY REPORT" in human
    assert "FULLY_COMPATIBLE" in human
    assert "Discovery Coverage:         100.0%" in human


def test_doctor_report_serialization():
    preflight = PreflightReport(
        project_root="/test",
        project_name="test",
        timestamp="2026-09-06T00:00:00Z",
        total_discovered=1,
        eligible_count=1,
        imprinted_count=1,
        metadata_only_count=0,
        excluded_count=0,
        unsupported_count=0,
        unprocessable_count=0,
        ambiguous_count=0,
        discovery_coverage=1.0,
        eligible_coverage=1.0,
        full_coverage=1.0,
        language_breakdown={},
        diagnostics=[],
        warnings=[],
        compatibility_status="fully_compatible",
    )
    doc = DoctorReport(
        preflight=preflight,
        imprint_bugs_suspected=0,
        project_issues=0,
        compatibility_issues=0,
        policy_exclusions=0,
        root_cause_analysis=["Project is clean."],
        recommendations=["Run imprint sign."],
        health_status="HEALTHY",
    )
    d = doc.to_dict()
    assert d["object_type"] == "imprint_doctor_report"
    assert d["health_status"] == "HEALTHY"
    assert d["triage"]["imprint_bugs_suspected"] == 0

    human = doc.to_human_report()
    assert "IMPRINT PROJECT DOCTOR" in human
    assert "HEALTHY" in human
