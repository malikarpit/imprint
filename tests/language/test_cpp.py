"""Tests for C++ language adapter."""

from imprint.languages.cpp import CppAdapter
from imprint.languages.base import ParseStatus


def test_cpp_adapter_parsing():
    adapter = CppAdapter()
    code = """
#include <iostream>
#include <vector>

// C++ Main
int main() {
    std::cout << "Hello C++" << std::endl;
    return 0;
}
"""
    res = adapter.parse(code, "main.cpp")
    assert res.status == ParseStatus.VALID
    assert "iostream" in res.imports
    assert len(res.comments) >= 1
