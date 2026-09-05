"""Tests for CSS language adapter."""

from imprint.languages.css import CssAdapter
from imprint.languages.base import ParseStatus


def test_css_adapter_parsing():
    adapter = CssAdapter()
    code = """
/* Main styles */
body {
    background-color: #000;
    color: #fff;
}
"""
    res = adapter.parse(code, "style.css")
    assert res.status == ParseStatus.VALID
    assert len(res.comments) >= 1
