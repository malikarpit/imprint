"""Tests for TypeScript language adapter."""

from imprint.languages.typescript import TypeScriptAdapter
from imprint.languages.base import ParseStatus


def test_ts_adapter_parsing():
    adapter = TypeScriptAdapter()
    code = """
import { useState } from 'react';

interface User {
    id: string;
}

// User greeting
export function greet(user: User): string {
    return "Hello " + user.id;
}
"""
    res = adapter.parse(code, "index.ts")
    assert res.status == ParseStatus.VALID
    assert "greet" in res.functions
    assert len(res.comments) >= 1
