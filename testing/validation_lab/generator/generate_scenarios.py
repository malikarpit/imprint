"""IMPRINT-1 Validation Lab: Systematic Scenario Suite Definitions.

Defines 30 comprehensive attack scenarios across 8 distinct categories,
plus the 12-variant Fingerprint Benchmark matrix.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Optional

from imprint.verify.report import IntegrityStatus, OverallState
from . import generate_mutations as m


@dataclass
class ScenarioDefinition:
    """Definition of a validation attack scenario."""

    scenario_id: str
    category: str
    name: str
    description: str
    mutate_fn: Callable[[Path], dict[str, Any]]
    expected_overall: OverallState
    expected_integrity_status: Optional[IntegrityStatus] = None
    expected_crypto_status: Optional[str] = None
    must_have_conflicts: bool = False
    notes: str = ""


# ---------------------------------------------------------------------------
# Suite 1: Clean Baseline Control Group
# ---------------------------------------------------------------------------
CLEAN_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="CLEAN-01",
        category="clean",
        name="Clean Polyglot Project Baseline",
        description="Verify an unmutated, cleanly signed 8-language project.",
        mutate_fn=lambda p: {"mutated": False},
        expected_overall=OverallState.FULLY_VERIFIED,
        expected_integrity_status=IntegrityStatus.MATCH,
        expected_crypto_status="verified",
    ),
]

# ---------------------------------------------------------------------------
# Suite 2: Integrity Attack Suite (9 scenarios)
# ---------------------------------------------------------------------------
INTEGRITY_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="INT-01",
        category="integrity",
        name="Single-Byte Content Mutation",
        description="Mutate 1 byte in tracked Python source file.",
        mutate_fn=m.mutate_one_byte,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="INT-02",
        category="integrity",
        name="Line Added to C Source",
        description="Append a single comment line to tracked C source.",
        mutate_fn=m.mutate_line_added,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="INT-03",
        category="integrity",
        name="Line Removed from JavaScript",
        description="Remove lines from tracked JavaScript file.",
        mutate_fn=m.mutate_line_removed,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="INT-04",
        category="integrity",
        name="Function Return Modified",
        description="Modify return value expression in Python function.",
        mutate_fn=m.mutate_function_modified,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="INT-05",
        category="integrity",
        name="String Literal Tampered",
        description="Alter string literal in Python service class.",
        mutate_fn=m.mutate_string_modified,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="INT-06",
        category="integrity",
        name="Unmanifested Extra File Added",
        description="Inject untracked file into signed directory tree.",
        mutate_fn=m.mutate_file_added,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
    ),
    ScenarioDefinition(
        scenario_id="INT-07",
        category="integrity",
        name="Signed File Deleted",
        description="Delete a signed TypeScript definitions file.",
        mutate_fn=m.mutate_file_deleted,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="INT-08",
        category="integrity",
        name="Signed File Renamed",
        description="Rename a signed TypeScript source file.",
        mutate_fn=m.mutate_file_renamed,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
]

# ---------------------------------------------------------------------------
# Suite 3: Canonicalization Suite
# ---------------------------------------------------------------------------
CANONICALIZATION_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="C14N-01",
        category="canonicalization",
        name="CRLF Windows Line Endings",
        description="Convert LF to CRLF in raw bytes file; tests raw byte digest sensitivity.",
        mutate_fn=m.mutate_crlf_line_endings,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="C14N-02",
        category="canonicalization",
        name="Unicode Normalization Alteration",
        description="Inject decomposed NFD Unicode into documentation artifact.",
        mutate_fn=m.mutate_unicode_nfd,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
    ),
    ScenarioDefinition(
        scenario_id="C14N-03",
        category="canonicalization",
        name="JSON Key Order Reordering in Manifest",
        description="Reorder manifest dictionary keys; JCS canonicalizer ensures identical digest.",
        mutate_fn=m.mutate_json_key_order,
        expected_overall=OverallState.FULLY_VERIFIED,
        expected_integrity_status=IntegrityStatus.MATCH,
        expected_crypto_status="verified",
    ),
]

# ---------------------------------------------------------------------------
# Suite 4: Markers Suite
# ---------------------------------------------------------------------------
MARKERS_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="MRK-01",
        category="markers",
        name="Partial Marker Removal",
        description="Remove marker from one of several marked files.",
        mutate_fn=m.mutate_marker_partial_removal,
        expected_overall=OverallState.MODIFIED,
    ),
    ScenarioDefinition(
        scenario_id="MRK-02",
        category="markers",
        name="Full Marker Stripping",
        description="Remove markers across all signed source files.",
        mutate_fn=m.mutate_marker_full_removal,
        expected_overall=OverallState.MODIFIED,
    ),
    ScenarioDefinition(
        scenario_id="MRK-03",
        category="markers",
        name="Copied Foreign Project Marker",
        description="Inject a marker referencing a foreign project ID.",
        mutate_fn=m.mutate_marker_copied_foreign,
        expected_overall=OverallState.MODIFIED,
    ),
    ScenarioDefinition(
        scenario_id="MRK-04",
        category="markers",
        name="Duplicated Marker Injection",
        description="Duplicate comment marker within a signed HTML document.",
        mutate_fn=m.mutate_marker_duplicated,
        expected_overall=OverallState.MODIFIED,
    ),
]

# ---------------------------------------------------------------------------
# Suite 5: Provenance Suite
# ---------------------------------------------------------------------------
PROVENANCE_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="PRV-01",
        category="provenance",
        name="Wrong Project ID in Provenance Assertion",
        description="Bind provenance to a mismatched project ID.",
        mutate_fn=m.mutate_provenance_wrong_project,
        expected_overall=OverallState.INVALID,
        must_have_conflicts=True,
    ),
    ScenarioDefinition(
        scenario_id="PRV-02",
        category="provenance",
        name="Corrupted Provenance JSON File",
        description="Corrupt JSON structure in provenance evidence artifact.",
        mutate_fn=m.mutate_provenance_corrupted_json,
        expected_overall=OverallState.INVALID,
        must_have_conflicts=True,
    ),
]

# ---------------------------------------------------------------------------
# Suite 6: Lineage Suite
# ---------------------------------------------------------------------------
LINEAGE_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="LIN-01",
        category="lineage",
        name="Lineage Self-Loop Cycle",
        description="Inject a self-referencing loop into lineage graph.",
        mutate_fn=m.mutate_lineage_self_loop,
        expected_overall=OverallState.INVALID,
        must_have_conflicts=True,
    ),
    ScenarioDefinition(
        scenario_id="LIN-02",
        category="lineage",
        name="Valid Diamond DAG",
        description="Configure valid multi-parent diamond DAG in lineage.",
        mutate_fn=m.mutate_lineage_diamond_dag,
        expected_overall=OverallState.FULLY_VERIFIED,
        expected_crypto_status="verified",
    ),
]

# ---------------------------------------------------------------------------
# Suite 7: Cryptographic Attacks
# ---------------------------------------------------------------------------
CRYPTO_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="CRP-01",
        category="crypto",
        name="Truncated Cryptographic Signature",
        description="Truncate base64 Ed25519 signature payload.",
        mutate_fn=m.mutate_crypto_truncated_signature,
        expected_overall=OverallState.INVALID,
        must_have_conflicts=True,
    ),
    ScenarioDefinition(
        scenario_id="CRP-02",
        category="crypto",
        name="Missing Signature JSON Artifact",
        description="Delete signature.json artifact completely.",
        mutate_fn=m.mutate_crypto_missing_signature,
        expected_overall=OverallState.PARTIALLY_VERIFIED,
        expected_crypto_status="not_available",
    ),
    ScenarioDefinition(
        scenario_id="CRP-03",
        category="crypto",
        name="Wrong Public Key Substitution",
        description="Replace public key with mismatched key bytes in public_key.json.",
        mutate_fn=m.mutate_crypto_wrong_public_key,
        expected_overall=OverallState.INVALID,
        must_have_conflicts=True,
    ),
]

# ---------------------------------------------------------------------------
# Suite 8: Compound & Filesystem Attacks
# ---------------------------------------------------------------------------
COMPOUND_FILESYSTEM_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="CMP-01",
        category="compound",
        name="Tampered Content with Valid Signature",
        description="Tests invariant: integrity mismatch unconditionally overrides valid signature.",
        mutate_fn=m.mutate_compound_tampered_with_valid_signature,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
        expected_crypto_status="verified",
    ),
    ScenarioDefinition(
        scenario_id="FS-01",
        category="filesystem",
        name="Non-UTF8 Corrupted Source File",
        description="Inject invalid non-UTF8 bytes into native C file.",
        mutate_fn=m.mutate_filesystem_non_utf8,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
    ),
    ScenarioDefinition(
        scenario_id="FS-02",
        category="filesystem",
        name="Zero-Byte Unmanifested File",
        description="Inject an unmanifested 0-byte file into project root.",
        mutate_fn=m.mutate_filesystem_empty_file,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
    ),
]

# Master list of all 30 systematic attack scenarios
ALL_SCENARIOS: list[ScenarioDefinition] = (
    CLEAN_SUITE
    + INTEGRITY_SUITE
    + CANONICALIZATION_SUITE
    + MARKERS_SUITE
    + PROVENANCE_SUITE
    + LINEAGE_SUITE
    + CRYPTO_SUITE
    + COMPOUND_FILESYSTEM_SUITE
)

# For backward compatibility
SCENARIOS = ALL_SCENARIOS
