"""Integration tests running the Validation Lab under pytest."""

from pathlib import Path
from testing.validation_lab.runner import run_validation_lab


def test_validation_lab_execution(tmp_path):
    output_dir = tmp_path / "lab_reports"
    success = run_validation_lab(output_dir=output_dir)
    assert success is True

    # Validate generated reports
    json_path = output_dir / "validation_lab_report.json"
    md_path = output_dir / "VALIDATION_LAB_REPORT.md"
    assert json_path.exists()
    assert md_path.exists()

    import json
    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert data["total_scenarios"] == 26
    assert data["passed_scenarios"] == 26
    assert data["pass_rate_percent"] == 100.0
