"""Tests for C language adapter."""

from imprint.languages.c import CAdapter
from imprint.languages.base import ParseStatus


def test_c_adapter_parsing():
    adapter = CAdapter()
    code = """
#include <stdio.h>

// Print greeting
int main(int argc, char** argv) {
    printf("Hello C\\n");
    return 0;
}
"""
    res = adapter.parse(code, "main.c")
    assert res.status == ParseStatus.VALID
    assert "stdio.h" in res.imports
    assert len(res.comments) >= 1
