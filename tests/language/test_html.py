"""Tests for HTML language adapter."""

from imprint.languages.html import HtmlAdapter
from imprint.languages.base import ParseStatus


def test_html_adapter_parsing():
    adapter = HtmlAdapter()
    code = """<!DOCTYPE html>
<html>
<head>
    <meta name="imprint-identity" content="IMPRINT-P-test12345">
    <title>IMPRINT Test</title>
</head>
<body>
    <!-- Main content -->
    <h1>Hello World</h1>
</body>
</html>
"""
    res = adapter.parse(code, "index.html")
    assert res.status == ParseStatus.VALID
    assert len(res.comments) >= 1
