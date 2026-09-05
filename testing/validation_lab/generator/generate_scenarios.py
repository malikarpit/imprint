"""IMPRINT-1 Validation Lab: Systematic Scenario Suite Definitions.

Defines 30 comprehensive attack scenarios across 8 distinct categories,
plus the 12-variant Fingerprint Benchmark matrix.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Optional

from imprint.diagnostics.models import DiagnosticOwner
from imprint.diagnostics.reason_codes import ReasonCode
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
    expected_diagnostic_owner: Optional[DiagnosticOwner] = None
    expected_reason_code: Optional[ReasonCode] = None
    expected_health_status: Optional[str] = None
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

# ---------------------------------------------------------------------------
# Suite 9: Diagnostics & Failure Ownership (DIAG-01 to DIAG-12)
# ---------------------------------------------------------------------------
DIAGNOSTICS_SUITE: list[ScenarioDefinition] = [
    ScenarioDefinition(
        scenario_id="DIAG-01",
        category="diagnostics",
        name="Unknown Language Source",
        description="Add Rust source file without registered adapter (owner=COMPATIBILITY, reason=NO_ADAPTER).",
        mutate_fn=m.mutate_diag_01_unknown_language,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
        expected_diagnostic_owner=DiagnosticOwner.COMPATIBILITY,
        expected_reason_code=ReasonCode.NO_ADAPTER,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-02",
        category="diagnostics",
        name="Unsupported File Extension",
        description="Add file with unknown extension .xyz (owner=COMPATIBILITY, reason=UNSUPPORTED_EXTENSION).",
        mutate_fn=m.mutate_diag_02_unsupported_extension,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
        expected_diagnostic_owner=DiagnosticOwner.COMPATIBILITY,
        expected_reason_code=ReasonCode.UNSUPPORTED_EXTENSION,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-03",
        category="diagnostics",
        name="Malformed Source Code Syntax Error",
        description="Inject syntax error into signed Python file (owner=PROJECT, reason=PARSER_ERROR).",
        mutate_fn=m.mutate_diag_03_syntax_error,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
        expected_diagnostic_owner=DiagnosticOwner.PROJECT,
        expected_reason_code=ReasonCode.PARSER_ERROR,
        expected_health_status="PROJECT_ACTION_REQUIRED",
    ),
    ScenarioDefinition(
        scenario_id="DIAG-04",
        category="diagnostics",
        name="Adapter Parser Internal Exception",
        description="Trigger unhandled exception in adapter parser (owner=IMPRINT, reason=ADAPTER_CRASH).",
        mutate_fn=m.mutate_diag_04_adapter_crash,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
        expected_diagnostic_owner=DiagnosticOwner.IMPRINT,
        expected_reason_code=ReasonCode.ADAPTER_CRASH,
        expected_health_status="IMPRINT_BUG_SUSPECTED",
    ),
    ScenarioDefinition(
        scenario_id="DIAG-05",
        category="diagnostics",
        name="Permission Denied on Source File",
        description="Remove read permissions on source file (owner=PROJECT, reason=PERMISSION_DENIED).",
        mutate_fn=m.mutate_diag_05_permission_denied,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
        expected_diagnostic_owner=DiagnosticOwner.PROJECT,
        expected_reason_code=ReasonCode.PERMISSION_DENIED,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-06",
        category="diagnostics",
        name="Broken Symlink in Tree",
        description="Inject broken symlink into source tree (owner=PROJECT, reason=SYMLINK_REJECTED).",
        mutate_fn=m.mutate_diag_06_broken_symlink,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
        expected_diagnostic_owner=DiagnosticOwner.PROJECT,
        expected_reason_code=ReasonCode.SYMLINK_REJECTED,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-07",
        category="diagnostics",
        name="Binary Data File Injected",
        description="Add binary file with null bytes (owner=COMPATIBILITY, reason=BINARY_UNSUPPORTED).",
        mutate_fn=m.mutate_diag_07_binary_file,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
        expected_diagnostic_owner=DiagnosticOwner.COMPATIBILITY,
        expected_reason_code=ReasonCode.BINARY_UNSUPPORTED,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-08",
        category="diagnostics",
        name="Deliberate Policy Exclusion Filter",
        description="Exclude file matching project policy pattern (owner=POLICY, reason=POLICY_EXCLUDED).",
        mutate_fn=m.mutate_diag_08_policy_exclusion,
        expected_overall=OverallState.FULLY_VERIFIED,
        expected_integrity_status=IntegrityStatus.MATCH,
        expected_diagnostic_owner=DiagnosticOwner.POLICY,
        expected_reason_code=ReasonCode.POLICY_EXCLUDED,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-09",
        category="diagnostics",
        name="Ambiguous Extensionless File",
        description="Add extensionless script without shebang (owner=PROJECT, reason=LANGUAGE_DETECTION_UNCERTAIN).",
        mutate_fn=m.mutate_diag_09_ambiguous_extension,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.EXTRA,
        expected_diagnostic_owner=DiagnosticOwner.PROJECT,
        expected_reason_code=ReasonCode.LANGUAGE_DETECTION_UNCERTAIN,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-10",
        category="diagnostics",
        name="Non-UTF8 Invalid Encoding",
        description="Inject invalid multi-byte non-UTF8 sequence (owner=PROJECT, reason=ENCODING_ERROR).",
        mutate_fn=m.mutate_diag_10_invalid_encoding,
        expected_overall=OverallState.MODIFIED,
        expected_integrity_status=IntegrityStatus.MISMATCH,
        expected_diagnostic_owner=DiagnosticOwner.PROJECT,
        expected_reason_code=ReasonCode.ENCODING_ERROR,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-11",
        category="diagnostics",
        name="Missing Manifest Evidence Reference",
        description="Delete required evidence artifact from evidence directory.",
        mutate_fn=m.mutate_diag_11_missing_manifest_evidence,
        expected_overall=OverallState.INVALID,
        must_have_conflicts=True,
    ),
    ScenarioDefinition(
        scenario_id="DIAG-12",
        category="diagnostics",
        name="Mixed Polyglot Multi-Failure Project",
        description="Complex polyglot state with simultaneous syntax error, unsupported language, and policy exclusion.",
        mutate_fn=m.mutate_diag_12_mixed_polyglot_failures,
        expected_overall=OverallState.MODIFIED,
        expected_health_status="PROJECT_ACTION_REQUIRED",
    ),
]

# Master list of all 38 systematic attack scenarios
ALL_SCENARIOS: list[ScenarioDefinition] = (
    CLEAN_SUITE
    + INTEGRITY_SUITE
    + CANONICALIZATION_SUITE
    + MARKERS_SUITE
    + PROVENANCE_SUITE
    + LINEAGE_SUITE
    + CRYPTO_SUITE
    + COMPOUND_FILESYSTEM_SUITE
    + DIAGNOSTICS_SUITE
)

# For backward compatibility
SCENARIOS = ALL_SCENARIOS
