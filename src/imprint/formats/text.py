"""IMPRINT-1 plain text format utilities."""

from __future__ import annotations


def inject_text_header(
    text_content: str,
    header_comment: str,
) -> str:
    """Inject a header comment at the top of a text file."""
    if header_comment in text_content:
        return text_content
    return f"{header_comment.strip()}\n{text_content}"
