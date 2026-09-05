"""Unit tests for the 7-stage diagnostic decision tree in FileClassifier."""

import pytest
from pathlib import Path
from imprint.diagnostics.classifier import FileClassifier
from imprint.diagnostics.models import (
    CapabilityLevel,
    DiagnosticOwner,
    FileDisposition,
)
from imprint.diagnostics.reason_codes import ReasonCode


def test_classifier_stages(tmp_path):
    root = tmp_path / "classifier_proj"
    root.mkdir()

    # 1. Excluded file
    build_dir = root / "build"
    build_dir.mkdir()
    excluded_file = build_dir / "output.txt"
    excluded_file.write_text("build artifact", encoding="utf-8")

    # 2. Empty file (0 bytes)
    empty_file = root / "empty.py"
    empty_file.write_bytes(b"")

    # 3. Binary file
    bin_file = root / "image.png"
    bin_file.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00")

    # 4. Metadata file
    doc_file = root / "README.md"
    doc_file.write_text("# Readme", encoding="utf-8")

    json_file = root / "config.json"
    json_file.write_text("{}", encoding="utf-8")

    # 5. Unsupported language
    go_file = root / "main.go"
    go_file.write_text("package main\n", encoding="utf-8")

    # 6. Unknown extension
    unknown_file = root / "data.xyz123"
    unknown_file.write_text("random content", encoding="utf-8")

    # 7. Valid Python source
    py_file = root / "good.py"
    py_file.write_text("def hello(): return 'world'\n", encoding="utf-8")

    # 8. Syntax error Python file
    bad_py = root / "syntax_err.py"
    bad_py.write_text("def broken(\n", encoding="utf-8")

    # 9. Encoding error Python file
    bad_enc = root / "bad_enc.py"
    bad_enc.write_bytes(b"# \xff\xfe non-utf8 invalid bytes\ndef f(): pass\n")

    classifier = FileClassifier(project_root=root)

    # Stage 1: Excluded
    r_excluded = classifier.classify(excluded_file)
    assert r_excluded.disposition == FileDisposition.POLICY_EXCLUDED
    assert r_excluded.owner == DiagnosticOwner.POLICY
    assert r_excluded.reason_code == ReasonCode.POLICY_EXCLUDED

    # Stage 3: Empty file
    r_empty = classifier.classify(empty_file)
    assert r_empty.disposition == FileDisposition.METADATA_ONLY
    assert r_empty.reason_code == ReasonCode.ZERO_BYTE_FILE
    assert r_empty.capability_level == CapabilityLevel.LEVEL_2_METADATA_COVERED

    # Stage 4: Binary
    r_bin = classifier.classify(bin_file)
    assert r_bin.disposition == FileDisposition.UNSUPPORTED
    assert r_bin.owner == DiagnosticOwner.COMPATIBILITY
    assert r_bin.reason_code == ReasonCode.BINARY_UNSUPPORTED

    # Stage 5: Metadata
    r_doc = classifier.classify(doc_file)
    assert r_doc.disposition == FileDisposition.METADATA_ONLY
    assert r_doc.reason_code == ReasonCode.METADATA_ONLY_FORMAT

    r_json = classifier.classify(json_file)
    assert r_json.disposition == FileDisposition.METADATA_ONLY

    # Stage 6: Known external language without Tier-1 adapter
    r_go = classifier.classify(go_file)
    assert r_go.disposition == FileDisposition.UNSUPPORTED
    assert r_go.owner == DiagnosticOwner.COMPATIBILITY
    assert r_go.reason_code == ReasonCode.NO_ADAPTER
    assert r_go.language_id == "go"

    # Stage 6: Unknown extension
    r_unk = classifier.classify(unknown_file)
    assert r_unk.disposition == FileDisposition.UNSUPPORTED
    assert r_unk.reason_code == ReasonCode.UNSUPPORTED_EXTENSION

    # Stage 7: Valid source
    r_py = classifier.classify(py_file)
    assert r_py.disposition == FileDisposition.IMPRINTED
    assert r_py.capability_level == CapabilityLevel.LEVEL_5_FULL_IMPRINT
    assert r_py.language_id == "python"

    # Syntax error
    r_syntax = classifier.classify(bad_py)
    assert r_syntax.disposition == FileDisposition.UNPROCESSABLE
    assert r_syntax.owner == DiagnosticOwner.PROJECT
    assert r_syntax.reason_code == ReasonCode.PARSER_ERROR

    # Encoding error
    r_enc = classifier.classify(bad_enc)
    assert r_enc.disposition == FileDisposition.UNPROCESSABLE
    assert r_enc.owner == DiagnosticOwner.PROJECT
    assert r_enc.reason_code == ReasonCode.ENCODING_ERROR
