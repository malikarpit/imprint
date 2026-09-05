"""Comprehensive unit tests covering attribution, comparator, registry versions, formats, vault, markers, and integrations."""

from datetime import datetime, timezone
from pathlib import Path
import tempfile
import pytest

# Attribution
from imprint.verify.attribution import (
    AttributionConclusion,
    EvidenceClass,
    EvidenceIndependence,
    EvidenceRecord,
    EvidenceReliability,
    EvidenceStatus,
    EvidenceStrength,
    evaluate_attribution,
)

# Comparator
from imprint.verify.comparator import compare_artifacts
from imprint.verify.report import IntegrityStatus

# Registry versions
from imprint.core.artifact import ArtifactIdentity, ArtifactOrigin, ArtifactVersion
from imprint.core.file_id import generate_id
from imprint.registry.versions import ReleaseRecord, VersionRegistry
from imprint.vault.storage import VaultStorage

# Formats
from imprint.formats.json import dump_json, load_json
from imprint.formats.yaml import dump_yaml, load_yaml
from imprint.formats.toml import load_toml
from imprint.formats.markdown import inject_attribution_section
from imprint.formats.text import inject_text_header
from imprint.formats.xml import extract_xml_imprint_tags

# Integrations
from imprint.integrations.ci import detect_ci
from imprint.integrations.docker import extract_dockerfile_labels, generate_docker_labels
from imprint.integrations.github import generate_github_workflow_yaml

# Vault
from imprint.vault.secrets import decrypt_private_key, encrypt_private_key

# Markers
from imprint.markers.visible import extract_visible_markers, format_readme_attribution
from imprint.markers.metadata import extract_metadata_markers
from imprint.markers.structural import extract_structural_markers

# Fingerprint components
from imprint.fingerprint.normalizer import (
    normalize_identifiers_python,
    normalize_whitespace,
    strip_comments_and_docstrings,
)
from imprint.fingerprint.structural import extract_structural_features
from imprint.fingerprint.stylistic import extract_stylistic_features
from imprint.fingerprint.semantic import extract_semantic_features


def test_evidence_attribution_evaluation():
    p_rec = EvidenceRecord(
        evidence_class=EvidenceClass.P,
        status=EvidenceStatus.CONFIRMED,
        strength=EvidenceStrength.VERY_STRONG,
    )
    i_rec = EvidenceRecord(
        evidence_class=EvidenceClass.I,
        status=EvidenceStatus.CONFIRMED,
        strength=EvidenceStrength.STRONG,
    )

    eval_result = evaluate_attribution([p_rec, i_rec])
    assert eval_result.evidence_level == "cryptographic_proof"
    assert eval_result.confidence == "high"


def test_comparator_matching_and_mismatch():
    with tempfile.TemporaryDirectory() as tmp_dir:
        root = Path(tmp_dir)
        (root / "file1.txt").write_text("content1", encoding="utf-8")
        (root / "file2.txt").write_text("content2", encoding="utf-8")

        from imprint.crypto.hashing import hash_file
        d1 = hash_file(root / "file1.txt")

        manifest_artifacts = [
            {
                "path": "file1.txt",
                "artifact_id": generate_id("F"),
                "version_id": generate_id("V"),
                "digest": {"algorithm": "sha256", "value": d1},
            },
            {
                "path": "file2.txt",
                "artifact_id": generate_id("F"),
                "version_id": generate_id("V"),
                "digest": {"algorithm": "sha256", "value": "0" * 64},  # Mismatch
            },
        ]

        comps, summary = compare_artifacts(root, manifest_artifacts)
        assert summary.matching == 1
        assert summary.modified == 1
        assert summary.status == IntegrityStatus.MISMATCH


def test_version_registry_crud():
    with tempfile.TemporaryDirectory() as tmp_dir:
        vault = VaultStorage(vault_dir=Path(tmp_dir))
        reg = VersionRegistry(vault)

        # Release record
        rel_id = generate_id("Q")
        rel = ReleaseRecord(
            release_id=rel_id,
            project_id=generate_id("P"),
            version_tag="v1.0.0",
            manifest_id=generate_id("MF"),
            signature_id=generate_id("S"),
        )
        reg.save_release(rel)
        loaded_rel = reg.load_release(rel_id)
        assert loaded_rel.release_id == rel_id
        assert loaded_rel.version_tag == "v1.0.0"


def test_formats_operations():
    # JSON
    sample_dict = {"a": 1, "b": "hello"}
    json_str = dump_json(sample_dict)
    assert load_json(json_str) == sample_dict

    # YAML
    yaml_str = dump_yaml(sample_dict)
    assert load_yaml(yaml_str) == sample_dict

    # TOML
    toml_str = "title = 'Test TOML'\n[owner]\nname = 'Tester'\n"
    toml_dict = load_toml(toml_str)
    assert toml_dict["title"] == "Test TOML"

    # Markdown
    md = "# Hello\n"
    injected_md = inject_attribution_section(md, "## Attribution\nAuthored with IMPRINT")
    assert "## Attribution" in injected_md

    # Text
    txt = "Line 1\nLine 2"
    injected_txt = inject_text_header(txt, "# Header")
    assert injected_txt.startswith("# Header\n")

    # XML
    xml = "<root><meta name='imprint-project' content='P-123'/></root>"
    tags = extract_xml_imprint_tags(xml)
    assert tags is not None


def test_vault_secrets_encryption():
    key = b"0" * 32
    passphrase = "correct horse battery staple"

    enc = encrypt_private_key(key, passphrase)
    dec = decrypt_private_key(enc, passphrase)
    assert dec == key

    with pytest.raises(Exception):
        decrypt_private_key(enc, "wrong passphrase")


def test_integrations():
    ci = detect_ci()
    assert isinstance(ci.is_ci, bool)

    dockerfile = "FROM python:3.11\nLABEL org.imprint.identity=\"IMPRINT-P-123\"\n"
    labels = extract_dockerfile_labels(dockerfile)
    assert labels.get("identity") == "IMPRINT-P-123"

    wf = generate_github_workflow_yaml()
    assert "actions/checkout" in wf


def test_markers_specialized():
    # Visible
    readme_text = "# Project\nSigned with IMPRINT: IMPRINT-P-0123456789\n"
    v_markers = extract_visible_markers(readme_text, "README.md")
    assert len(v_markers) >= 1

    # Metadata
    html_text = "<html><head><meta name=\"imprint-identity\" content=\"IMPRINT-P-123\"></head></html>"
    m_markers = extract_metadata_markers(html_text, "index.html")
    assert len(m_markers) >= 1

    # Structural
    code = "@imprint(id='IMPRINT-P-123', project='IMPRINT-P-123')\ndef func(): pass\n"
    s_markers = extract_structural_markers(code, "test.py")
    assert len(s_markers) >= 1


def test_fingerprint_modules():
    code = """
# Header comment
def calculate(value: int) -> int:
    '''Calculate docstring.'''
    if value > 0:
        return value * 2
    return 0
"""
    norm_ws = normalize_whitespace(code)
    assert len(norm_ws) > 0

    stripped = strip_comments_and_docstrings(code, "python")
    assert "# Header comment" not in stripped

    norm_ids = normalize_identifiers_python(code)
    assert "_var_" in norm_ids

    struct_feats = extract_structural_features(code, "python")
    assert len(struct_feats) >= 1

    style_feats = extract_stylistic_features(code)
    assert len(style_feats) >= 1

    sem_feats = extract_semantic_features(code, "python")
    assert len(sem_feats) >= 1
