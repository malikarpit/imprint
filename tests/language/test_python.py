"""Tests for Python language adapter."""

from imprint.languages.python import PythonAdapter
from imprint.languages.base import ParseStatus


def test_python_adapter_parsing():
    adapter = PythonAdapter()
    code = """
import os
from sys import argv

def greet(name: str) -> str:
    # return greeting
    return f"Hello {name}"

class User:
    pass
"""
    res = adapter.parse(code, "test.py")
    assert res.status == ParseStatus.VALID
    assert "greet" in res.functions
    assert "User" in res.classes
    assert len(res.comments) >= 1
    assert "os" in res.imports
