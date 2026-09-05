"""End-to-end tests for fingerprint extraction, comparison, and transformation resistance."""

from __future__ import annotations

import json
from pathlib import Path

from imprint.cli.main import EXIT_SUCCESS, main
from imprint.fingerprint.engine import extract_project_fingerprint
from imprint.fingerprint.scoring import compare_fingerprints
from imprint.verify import verify_project
from imprint.verify.report import OverallState


def _init_and_sign(tmp_path: Path) -> None:
    code = (
        "def compute_total(items, tax_rate):\n"
        "    # calculate subtotal\n"
        "    subtotal = sum(items)\n"
        "    return subtotal * (1.0 + tax_rate)\n\n"
        "def format_summary(name, total):\n"
        "    return f'{name}: {total:.2f}'\n"
    )
    (tmp_path / "calc.py").write_text(code, encoding="utf-8")
    assert main(["--project", str(tmp_path), "init", "--name", "Fingerprint Test Project"]) == EXIT_SUCCESS
    assert main(["--project", str(tmp_path), "sign", "--non-interactive"]) == EXIT_SUCCESS


def test_fingerprint_exact_match(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    evidence_file = tmp_path / ".imprint" / "evidence" / "fingerprint.json"
    assert evidence_file.exists()

    result = verify_project(tmp_path)
    assert result.overall_state is OverallState.FULLY_VERIFIED
    assert result.fingerprint.status == "match"
    assert result.fingerprint.similarity == 1.0
    assert result.fingerprint.coverage > 0.0


def test_fingerprint_formatting_resistance(tmp_path: Path) -> None:
    proj_a = tmp_path / "orig"
    proj_b = tmp_path / "formatted"
    proj_a.mkdir()
    proj_b.mkdir()

    _init_and_sign(proj_a)
    fp_a = extract_project_fingerprint(proj_a)

    # Format variation: altered blank lines, extra spacing, comment change
    formatted_code = (
        "\n\n\ndef compute_total(items, tax_rate):\n\n"
        "    # modified comment whitespace\n"
        "    subtotal = sum(items)\n\n"
        "    return subtotal * (1.0 + tax_rate)\n\n\n"
        "def format_summary(name, total):\n\n"
        "    return f\"{name}: {total:.2f}\"\n"
    )
    (proj_b / "calc.py").write_text(formatted_code, encoding="utf-8")
    fp_b = extract_project_fingerprint(proj_b)

    comparison = compare_fingerprints(fp_a, fp_b)
    # Structural features must remain stable despite whitespace/formatting changes
    assert comparison.per_family.get("structural", 0.0) >= 0.65
    assert comparison.coverage > 0.0


def test_fingerprint_refactoring_resistance(tmp_path: Path) -> None:
    proj_a = tmp_path / "v1"
    proj_b = tmp_path / "v2"
    proj_a.mkdir()
    proj_b.mkdir()

    _init_and_sign(proj_a)
    fp_a = extract_project_fingerprint(proj_a)

    # Function reordering and variable renaming
    refactored_code = (
        "def format_summary(label, amount):\n"
        "    return f'{label}: {amount:.2f}'\n\n"
        "def compute_total(vals, rate):\n"
        "    # compute total\n"
        "    acc = sum(vals)\n"
        "    factor = 1.0 + rate\n"
        "    return acc * factor\n"
    )
    (proj_b / "calc.py").write_text(refactored_code, encoding="utf-8")
    fp_b = extract_project_fingerprint(proj_b)

    comparison = compare_fingerprints(fp_a, fp_b)
    # Feature similarity remains measurable and positive
    assert comparison.overall_similarity > 0.50
    assert comparison.coverage > 0.0


def test_fingerprint_ai_rewrite_boundary(tmp_path: Path) -> None:
    proj_a = tmp_path / "v1"
    proj_b = tmp_path / "rewrite"
    proj_a.mkdir()
    proj_b.mkdir()

    _init_and_sign(proj_a)
    fp_a = extract_project_fingerprint(proj_a)

    # Completely different architecture (class-based OOP approach)
    rewritten_code = (
        "import dataclasses\n\n"
        "@dataclasses.dataclass\n"
        "class InvoiceProcessor:\n"
        "    items: list[float]\n"
        "    rate: float\n\n"
        "    def execute(self) -> float:\n"
        "        import functools\n"
        "        import operator\n"
        "        total = functools.reduce(operator.add, self.items, 0.0)\n"
        "        return total * (1.0 + self.rate)\n"
    )
    (proj_b / "calc.py").write_text(rewritten_code, encoding="utf-8")
    fp_b = extract_project_fingerprint(proj_b)

    comparison = compare_fingerprints(fp_a, fp_b)
    # Structural features accurately reflect significant architectural departure
    assert comparison.overall_similarity < 0.90


def test_fingerprint_absent_references_reports_unavailable(tmp_path: Path) -> None:
    _init_and_sign(tmp_path)
    manifest_file = tmp_path / ".imprint" / "manifest.json"
    manifest = json.loads(manifest_file.read_text("utf-8"))
    manifest["fingerprint_refs"] = []
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")

    result = verify_project(tmp_path)
    assert result.fingerprint.status == "not_available"
    assert result.fingerprint.similarity == 0.0
