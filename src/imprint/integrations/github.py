"""IMPRINT-1 GitHub integration."""

from __future__ import annotations

from typing import Optional


def generate_github_workflow_yaml() -> str:
    """Generate a standard GitHub Actions workflow for IMPRINT verification in CI."""
    return """name: IMPRINT Verification

on:
  push:
    branches: [ main, master ]
  pull_request:
    branches: [ main, master ]

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install IMPRINT
        run: |
          python -m pip install --upgrade pip
          pip install imprint
      - name: Verify IMPRINT Integrity
        run: |
          imprint verify --json
"""
