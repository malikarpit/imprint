"""Tests for SQL language adapter."""

from imprint.languages.sql import SqlAdapter
from imprint.languages.base import ParseStatus


def test_sql_adapter_parsing():
    adapter = SqlAdapter()
    code = """
-- Create users table
CREATE TABLE users (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);
"""
    res = adapter.parse(code, "schema.sql")
    assert res.status == ParseStatus.VALID
    assert len(res.comments) >= 1
