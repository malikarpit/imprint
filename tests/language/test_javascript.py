"""Tests for JavaScript language adapter."""

from imprint.languages.javascript import JavaScriptAdapter
from imprint.languages.base import ParseStatus


def test_js_adapter_parsing():
    adapter = JavaScriptAdapter()
    code = """
import express from 'express';

// Create app
function startApp() {
    const app = express();
    return app;
}
"""
    res = adapter.parse(code, "app.js")
    assert res.status == ParseStatus.VALID
    assert "startApp" in res.functions
    assert len(res.comments) >= 1
