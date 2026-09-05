"""Unit tests for fingerprint feature extraction and similarity scoring."""

import pytest
from imprint.fingerprint.engine import compare_project_fingerprints
from imprint.fingerprint.extractor import extract_file_fingerprint
from imprint.fingerprint.model import FingerprintFamily


def test_python_fingerprint_extraction():
    code = """
def add(x: int, y: int) -> int:
    # Add two numbers
    return x + y

class Calculator:
    '''Simple calculator class.'''
    def __init__(self):
        self.result = 0
"""
    fp = extract_file_fingerprint(code, "calc.py", language_id="python")
    assert fp.sample_count == 1
    assert len(fp.features) > 0


def test_fingerprint_scoring_identical():
    code = "def sample(): return 42\n"
    fp1 = extract_file_fingerprint(code, "sample.py", language_id="python")
    fp2 = extract_file_fingerprint(code, "sample.py", language_id="python")

    cmp = compare_project_fingerprints(fp1, fp2)
    assert cmp["overall_similarity"] >= 0.9
