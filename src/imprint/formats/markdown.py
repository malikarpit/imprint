"""IMPRINT-1 Markdown format utilities."""

from __future__ import annotations

import re
from typing import Optional


def inject_attribution_section(
    markdown_content: str,
    attribution_text: str,
) -> str:
    """Append or update an Attribution section in a Markdown document."""
    if "## Attribution" in markdown_content or "# Attribution" in markdown_content:
        return markdown_content

    # Append at the end
    clean = markdown_content.rstrip()
    return f"{clean}\n\n{attribution_text.strip()}\n"
