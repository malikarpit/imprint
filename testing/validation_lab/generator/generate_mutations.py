"""IMPRINT-1 Validation Lab: Systematic Mutation Library.

Provides reusable, reproducible mutation primitives across all 12 attack vectors:
Integrity, Canonicalization, Markers, Fingerprint (F0-F11), Provenance, Lineage,
Crypto, Compound, Filesystem, Git, and Key Rotation.
"""

from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# 1. Integrity Mutations
# ---------------------------------------------------------------------------

def mutate_one_byte(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "math_ops.py"
    text = target.read_text(encoding="utf-8")
    mutated = text.replace("total: float = 0.0", "total: float = 1.0", 1)
    target.write_text(mutated, encoding="utf-8")
    return {"vector": "integrity", "type": "one_byte_change", "target": "src/python_pkg/math_ops.py"}


def mutate_line_added(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "native_c" / "fast_ops.c"
    text = target.read_text(encoding="utf-8")
    mutated = text + "\n/* Extra line injected after signing */\n"
    target.write_text(mutated, encoding="utf-8")
    return {"vector": "integrity", "type": "line_added", "target": "src/native_c/fast_ops.c"}


def mutate_line_removed(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "frontend_js" / "client.js"
    lines = target.read_text(encoding="utf-8").splitlines()
    mutated = "\n".join(lines[:-2]) + "\n"
    target.write_text(mutated, encoding="utf-8")
    return {"vector": "integrity", "type": "line_removed", "target": "src/frontend_js/client.js"}


def mutate_function_modified(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "math_ops.py"
    text = target.read_text(encoding="utf-8")
    mutated = text.replace("return total", "return total * 2.0", 1)
    target.write_text(mutated, encoding="utf-8")
    return {"vector": "integrity", "type": "function_modified", "target": "src/python_pkg/math_ops.py"}


def mutate_string_modified(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "service.py"
    text = target.read_text(encoding="utf-8")
    mutated = text.replace('f"processed_{key}"', 'f"tampered_{key}"', 1)
    target.write_text(mutated, encoding="utf-8")
    return {"vector": "integrity", "type": "string_modified", "target": "src/python_pkg/service.py"}


def mutate_file_added(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "extra_untracked.py"
    target.write_text('"""Untracked file."""\nvalue = 42\n', encoding="utf-8")
    return {"vector": "integrity", "type": "file_added", "target": "src/python_pkg/extra_untracked.py"}


def mutate_file_deleted(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "frontend_ts" / "types.ts"
    target.unlink()
    return {"vector": "integrity", "type": "file_deleted", "target": "src/frontend_ts/types.ts"}


def mutate_file_renamed(project_dir: Path) -> dict[str, Any]:
    src = project_dir / "src" / "frontend_ts" / "app.ts"
    dst = project_dir / "src" / "frontend_ts" / "app_renamed.ts"
    src.rename(dst)
    return {"vector": "integrity", "type": "file_renamed", "target": "src/frontend_ts/app.ts"}


# ---------------------------------------------------------------------------
# 2. Canonicalization Mutations
# ---------------------------------------------------------------------------

def mutate_crlf_line_endings(project_dir: Path) -> dict[str, Any]:
    """Toggle LF <-> CRLF line endings in a source file to test raw byte digest sensitivity."""
    target = project_dir / "src" / "python_pkg" / "service.py"
    raw = target.read_bytes()
    if b"\r\n" in raw:
        mutated = raw.replace(b"\r\n", b"\n")
    else:
        mutated = raw.replace(b"\n", b"\r\n")
    target.write_bytes(mutated)
    return {"vector": "canonicalization", "type": "crlf_conversion", "target": "src/python_pkg/service.py"}


def mutate_unicode_nfd(project_dir: Path) -> dict[str, Any]:
    """Convert unicode strings from NFC to NFD decomposed form."""
    target = project_dir / "README.md"
    text = target.read_text(encoding="utf-8")
    nfd_text = unicodedata.normalize("NFD", text + "\nUnicode: résumé -> café\n")
    target.write_text(nfd_text, encoding="utf-8")
    return {"vector": "canonicalization", "type": "unicode_nfd", "target": "README.md"}


def mutate_json_key_order(project_dir: Path) -> dict[str, Any]:
    """Reorder keys in manifest without altering logical meaning."""
    manifest_path = project_dir / ".imprint" / "manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    # Reversing keys in manifest dictionary
    reversed_dict = {k: data[k] for k in reversed(list(data.keys()))}
    manifest_path.write_text(json.dumps(reversed_dict, indent=4), encoding="utf-8")
    return {"vector": "canonicalization", "type": "json_key_order", "target": ".imprint/manifest.json"}


# ---------------------------------------------------------------------------
# 3. Marker Mutations
# ---------------------------------------------------------------------------

def mutate_marker_partial_removal(project_dir: Path) -> dict[str, Any]:
    """Remove marker from one of several marked files."""
    target = project_dir / "src" / "native_c" / "fast_ops.c"
    lines = target.read_text(encoding="utf-8").splitlines()
    filtered = [l for l in lines if "IMPRINT: M1" not in l]
    target.write_text("\n".join(filtered) + "\n", encoding="utf-8")
    return {"vector": "markers", "type": "partial_removal", "target": "src/native_c/fast_ops.c"}


def mutate_marker_full_removal(project_dir: Path) -> dict[str, Any]:
    """Remove markers across all marked files."""
    for p in project_dir.rglob("*"):
        if p.is_file() and not str(p).startswith(str(project_dir / ".imprint")):
            try:
                text = p.read_text(encoding="utf-8")
                if "IMPRINT: M1" in text:
                    lines = [l for l in text.splitlines() if "IMPRINT: M1" not in l]
                    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
            except Exception:
                pass
    return {"vector": "markers", "type": "full_removal"}


def mutate_marker_copied_foreign(project_dir: Path) -> dict[str, Any]:
    """Inject a marker from an external project into an existing source file."""
    target = project_dir / "src" / "frontend_js" / "client.js"
    text = target.read_text(encoding="utf-8")
    tampered = text + "\n// IMPRINT: M1 IMPRINT-P-FOREIGN8888 IMPRINT-R-ATTACKER99\n"
    target.write_text(tampered, encoding="utf-8")
    return {"vector": "markers", "type": "copied_foreign_marker", "target": "src/frontend_js/client.js"}


def mutate_marker_duplicated(project_dir: Path) -> dict[str, Any]:
    """Duplicate an existing marker within the same file."""
    target = project_dir / "public" / "index.html"
    text = target.read_text(encoding="utf-8")
    tampered = text.replace("<!-- IMPRINT: M1", "<!-- IMPRINT: M1", 1) + "\n<!-- IMPRINT: M1 DUPLICATE -->\n"
    target.write_text(tampered, encoding="utf-8")
    return {"vector": "markers", "type": "duplicated_marker", "target": "public/index.html"}


# ---------------------------------------------------------------------------
# 4. Fingerprint Benchmark Generator (F0 - F11)
# ---------------------------------------------------------------------------

BASE_CODE_F0 = '''def calculate_metrics(values: list[float]) -> dict[str, float]:
    """Calculate basic statistical metrics from numerical values."""
    if not values:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    total = 0.0
    for val in values:
        total += float(val)
    mean = total / len(values)
    return {"count": float(len(values)), "total": total, "mean": mean}
'''

def get_fingerprint_variants() -> dict[str, str]:
    """Return 12 systematic variations of code for the similarity matrix benchmark."""
    return {
        "F0_original": BASE_CODE_F0,
        "F1_formatting_only": '''def calculate_metrics( values : list[float] ) -> dict[str, float]:

    """Calculate basic statistical metrics from numerical values."""

    if not values:
        return { "count": 0.0, "total": 0.0, "mean": 0.0 }

    total = 0.0

    for val in values:
        total += float( val )

    mean = total / len( values )

    return { "count": float( len( values ) ), "total": total, "mean": mean }
''',
        "F2_variable_rename": '''def calculate_metrics(numbers: list[float]) -> dict[str, float]:
    """Calculate basic statistical metrics from numerical values."""
    if not numbers:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    accumulator = 0.0
    for num in numbers:
        accumulator += float(num)
    avg = accumulator / len(numbers)
    return {"count": float(len(numbers)), "total": accumulator, "mean": avg}
''',
        "F3_function_rename": '''def compute_summary_stats(values: list[float]) -> dict[str, float]:
    """Calculate basic statistical metrics from numerical values."""
    if not values:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    total = 0.0
    for val in values:
        total += float(val)
    mean = total / len(values)
    return {"count": float(len(values)), "total": total, "mean": mean}
''',
        "F4_function_reorder": '''def helper_empty() -> dict[str, float]:
    return {"count": 0.0, "total": 0.0, "mean": 0.0}

def calculate_metrics(values: list[float]) -> dict[str, float]:
    """Calculate basic statistical metrics from numerical values."""
    if not values:
        return helper_empty()
    total = 0.0
    for val in values:
        total += float(val)
    mean = total / len(values)
    return {"count": float(len(values)), "total": total, "mean": mean}
''',
        "F5_helper_extraction": '''def _sum_numbers(nums: list[float]) -> float:
    s = 0.0
    for x in nums:
        s += float(x)
    return s

def calculate_metrics(values: list[float]) -> dict[str, float]:
    """Calculate basic statistical metrics from numerical values."""
    if not values:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    total = _sum_numbers(values)
    mean = total / len(values)
    return {"count": float(len(values)), "total": total, "mean": mean}
''',
        "F6_refactoring": '''def calculate_metrics(values: list[float]) -> dict[str, float]:
    """Calculate basic statistical metrics from numerical values."""
    if not values:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    total = sum(float(val) for val in values)
    mean = total / len(values)
    return {"count": float(len(values)), "total": total, "mean": mean}
''',
        "F7_comment_removal": '''def calculate_metrics(values: list[float]) -> dict[str, float]:
    if not values:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    total = 0.0
    for val in values:
        total += float(val)
    mean = total / len(values)
    return {"count": float(len(values)), "total": total, "mean": mean}
''',
        "F8_structural_rewrite": '''class MetricCalculator:
    def __init__(self, values: list[float]) -> None:
        self.values = values

    def compute(self) -> dict[str, float]:
        if not self.values:
            return {"count": 0.0, "total": 0.0, "mean": 0.0}
        total = sum(self.values)
        return {"count": float(len(self.values)), "total": total, "mean": total / len(self.values)}

def calculate_metrics(values: list[float]) -> dict[str, float]:
    return MetricCalculator(values).compute()
''',
        "F9_partial_rewrite": '''def calculate_metrics(values: list[float]) -> dict[str, float]:
    """Compute trimmed stats."""
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    if n == 0:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    tot = float(sum(sorted_vals))
    return {"count": float(n), "total": tot, "mean": tot / n, "median": float(sorted_vals[n // 2])}
''',
        "F10_ai_style_rewrite": '''from typing import Final, Mapping

def calculate_metrics(values: Sequence[float]) -> Mapping[str, float]:
    """Summarizes sequence data with count, sum, and average."""
    size: Final[int] = len(values)
    if size == 0:
        return {"count": 0.0, "total": 0.0, "mean": 0.0}
    acc: float = sum(map(float, values))
    return {"count": float(size), "total": acc, "mean": acc / size}
''',
        "F11_completely_different": '''def reverse_and_encode(text: str) -> str:
    """A completely different string reversal function."""
    import base64
    rev = text[::-1]
    return base64.b64encode(rev.encode("utf-8")).decode("ascii")
''',
    }


# ---------------------------------------------------------------------------
# 5. Provenance & Lineage Mutations
# ---------------------------------------------------------------------------

def mutate_provenance_wrong_project(project_dir: Path) -> dict[str, Any]:
    prov_path = project_dir / ".imprint" / "evidence" / "provenance.json"
    data = json.loads(prov_path.read_text(encoding="utf-8"))
    data["project_id"] = "IMPRINT-P-WRONGPROJECT01"
    prov_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"vector": "provenance", "type": "wrong_project_id", "target": ".imprint/evidence/provenance.json"}


def mutate_provenance_corrupted_json(project_dir: Path) -> dict[str, Any]:
    prov_path = project_dir / ".imprint" / "evidence" / "provenance.json"
    prov_path.write_text("{ unclosed_json: true, ", encoding="utf-8")
    return {"vector": "provenance", "type": "corrupted_json", "target": ".imprint/evidence/provenance.json"}


def mutate_lineage_self_loop(project_dir: Path) -> dict[str, Any]:
    lineage_path = project_dir / ".imprint" / "evidence" / "lineage.json"
    data = json.loads(lineage_path.read_text(encoding="utf-8"))
    pid = data.get("project_id", "IMPRINT-P-LAB000000001")
    data["edges"] = [{"source_id": pid, "target_id": pid, "relation": "derived_from"}]
    lineage_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"vector": "lineage", "type": "self_loop", "target": ".imprint/evidence/lineage.json"}


def mutate_lineage_diamond_dag(project_dir: Path) -> dict[str, Any]:
    lineage_path = project_dir / ".imprint" / "evidence" / "lineage.json"
    data = json.loads(lineage_path.read_text(encoding="utf-8"))
    pid = data.get("project_id", "IMPRINT-P-LAB000000001")
    data["edges"] = [
        {"source_id": pid, "target_id": "IMPRINT-P-BRANCH_B", "relation": "derived_from"},
        {"source_id": pid, "target_id": "IMPRINT-P-BRANCH_C", "relation": "derived_from"},
        {"source_id": "IMPRINT-P-BRANCH_B", "target_id": "IMPRINT-P-ROOT_A", "relation": "forked_from"},
        {"source_id": "IMPRINT-P-BRANCH_C", "target_id": "IMPRINT-P-ROOT_A", "relation": "forked_from"},
    ]
    lineage_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"vector": "lineage", "type": "diamond_dag", "target": ".imprint/evidence/lineage.json"}


# ---------------------------------------------------------------------------
# 6. Cryptographic Mutations
# ---------------------------------------------------------------------------

def mutate_crypto_truncated_signature(project_dir: Path) -> dict[str, Any]:
    sig_path = project_dir / ".imprint" / "signature.json"
    data = json.loads(sig_path.read_text(encoding="utf-8"))
    sig_val = data.get("signature", "")
    data["signature"] = sig_val[:len(sig_val) // 2]
    sig_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"vector": "crypto", "type": "truncated_signature", "target": ".imprint/signature.json"}


def mutate_crypto_missing_signature(project_dir: Path) -> dict[str, Any]:
    sig_path = project_dir / ".imprint" / "signature.json"
    sig_path.unlink()
    return {"vector": "crypto", "type": "missing_signature", "target": ".imprint/signature.json"}


def mutate_crypto_wrong_public_key(project_dir: Path) -> dict[str, Any]:
    pub_path = project_dir / ".imprint" / "public_key.json"
    data = json.loads(pub_path.read_text(encoding="utf-8"))
    # Invert first 4 hex characters
    hex_val = data.get("public_key_hex", "")
    tampered_hex = ("0000" if not hex_val.startswith("0000") else "ffff") + hex_val[4:]
    data["public_key_hex"] = tampered_hex
    pub_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"vector": "crypto", "type": "wrong_public_key", "target": ".imprint/public_key.json"}


# ---------------------------------------------------------------------------
# 7. Filesystem & Compound Mutations
# ---------------------------------------------------------------------------

def mutate_filesystem_non_utf8(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "native_c" / "encoding_corrupt.c"
    target.write_bytes(b"#include <stdio.h>\n// Non-utf8: \xfe\xff invalid\nint x = 1;\n")
    return {"vector": "filesystem", "type": "non_utf8_source", "target": "src/native_c/encoding_corrupt.c"}


def mutate_filesystem_empty_file(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "empty_file.py"
    target.write_bytes(b"")
    return {"vector": "filesystem", "type": "zero_byte_file", "target": "src/python_pkg/empty_file.py"}


def mutate_compound_tampered_with_valid_signature(project_dir: Path) -> dict[str, Any]:
    """Tamper with a file while leaving signature and markers valid."""
    target = project_dir / "src" / "python_pkg" / "service.py"
    text = target.read_text(encoding="utf-8")
    target.write_text(text + "\n# Extra comment injected\n", encoding="utf-8")
    return {
        "vector": "compound",
        "type": "content_tampered_sig_intact",
        "target": "src/python_pkg/service.py",
        "notes": "Tests that integrity failure unconditionally overrides valid cryptographic signature.",
    }


# ---------------------------------------------------------------------------
# 8. Diagnostic & Failure Ownership Mutations (DIAG-01 to DIAG-12)
# ---------------------------------------------------------------------------

def mutate_diag_01_unknown_language(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "native_c" / "extra_algo.rs"
    target.write_text("fn calculate() -> i32 { 42 }\n", encoding="utf-8")
    return {"vector": "diagnostics", "type": "unknown_language", "target": "src/native_c/extra_algo.rs"}


def mutate_diag_02_unsupported_extension(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "custom" / "archive.xyz"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("CUSTOM_BINARY_ENCODED_STREAM\n", encoding="utf-8")
    return {"vector": "diagnostics", "type": "unsupported_extension", "target": "src/custom/archive.xyz"}


def mutate_diag_03_syntax_error(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "math_ops.py"
    target.write_text("def broken_syntax(\n    total = [1, 2,\n", encoding="utf-8")
    return {"vector": "diagnostics", "type": "syntax_error", "target": "src/python_pkg/math_ops.py"}


class LabCrashingAdapter:
    @property
    def language_id(self) -> str:
        return "pycrash"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".pycrash",)

    def comment_prefix(self) -> str:
        return "#"

    def parse(self, content: str, file_path: str = ""):
        raise RuntimeError("Synthetic internal AST recursion bug in IMPRINT engine")

    def extract_comments(self, content: str):
        return []

    def extract_imports(self, content: str):
        return []

    def extract_functions(self, content: str):
        return []

    def extract_fingerprint_features(self, content: str):
        return []


def mutate_diag_04_adapter_crash(project_dir: Path) -> dict[str, Any]:
    from imprint.languages.registry import get_registry
    registry = get_registry()
    if not registry.get_by_extension(".pycrash"):
        registry.register(LabCrashingAdapter())  # type: ignore[arg-type]

    target = project_dir / "src" / "python_pkg" / "crash_test.pycrash"
    target.write_text("# will cause crash\n", encoding="utf-8")
    return {"vector": "diagnostics", "type": "adapter_crash", "target": "src/python_pkg/crash_test.pycrash"}


def mutate_diag_05_permission_denied(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "unreadable.py"
    target.write_text("hidden = 1\n", encoding="utf-8")
    import os
    os.chmod(target, 0o000)
    return {"vector": "diagnostics", "type": "permission_denied", "target": "src/python_pkg/unreadable.py"}


def mutate_diag_06_broken_symlink(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "service.py"
    target.unlink()
    try:
        target.symlink_to(project_dir / "src" / "python_pkg" / "nonexistent_target.py")
    except OSError:
        pass
    return {"vector": "diagnostics", "type": "broken_symlink", "target": "src/python_pkg/service.py"}


def mutate_diag_07_binary_file(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "assets" / "blob.bin"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"\x00\x01\x02\x03\x04\x00\x05")
    return {"vector": "diagnostics", "type": "binary_file", "target": "src/assets/blob.bin"}


def mutate_diag_08_policy_exclusion(project_dir: Path) -> dict[str, Any]:
    target = project_dir / ".env"
    target.write_text("SECRET_API_KEY=lab_secret\n", encoding="utf-8")
    return {"vector": "diagnostics", "type": "policy_exclusion", "target": ".env"}


def mutate_diag_09_ambiguous_extension(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "bin" / "worker_script"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("run worker process without header\n", encoding="utf-8")
    return {"vector": "diagnostics", "type": "ambiguous_extension", "target": "bin/worker_script"}


def mutate_diag_10_invalid_encoding(project_dir: Path) -> dict[str, Any]:
    target = project_dir / "src" / "python_pkg" / "math_ops.py"
    target.write_bytes(b"# Python math\nx = \"\x80\x81\xfe\xff\"\n")
    return {"vector": "diagnostics", "type": "invalid_encoding", "target": "src/python_pkg/math_ops.py"}


def mutate_diag_11_missing_manifest_evidence(project_dir: Path) -> dict[str, Any]:
    target = project_dir / ".imprint" / "evidence" / "provenance.json"
    if target.exists():
        target.unlink()
    return {"vector": "diagnostics", "type": "missing_manifest_evidence", "target": ".imprint/evidence/provenance.json"}


def mutate_diag_12_mixed_polyglot_failures(project_dir: Path) -> dict[str, Any]:
    p1 = project_dir / "src" / "python_pkg" / "math_ops.py"
    p1.write_text("def broken_syntax(\n", encoding="utf-8")
    p2 = project_dir / "src" / "extra.rs"
    p2.write_text("fn test() {}\n", encoding="utf-8")
    p3 = project_dir / ".env"
    p3.write_text("FOO=bar\n", encoding="utf-8")
    return {"vector": "diagnostics", "type": "mixed_polyglot_failures", "target": "src/python_pkg/math_ops.py"}
