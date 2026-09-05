"""IMPRINT-1 Docker integration and OCI metadata labels."""

from __future__ import annotations

import re
from typing import Optional


def generate_docker_labels(
    identity_id: str,
    project_id: str,
    manifest_id: Optional[str] = None,
) -> str:
    """Generate OCI-compliant Dockerfile LABEL directives for IMPRINT attribution."""
    lines = [
        f'LABEL org.imprint.identity="{identity_id}"',
        f'LABEL org.imprint.project="{project_id}"',
    ]
    if manifest_id:
        lines.append(f'LABEL org.imprint.manifest="{manifest_id}"')
    return "\n".join(lines)


def extract_dockerfile_labels(dockerfile_content: str) -> dict[str, str]:
    """Extract IMPRINT labels from Dockerfile text."""
    labels: dict[str, str] = {}
    label_re = re.compile(r'LABEL\s+org\.imprint\.([a-zA-Z0-9_-]+)=["\']?([^"\'\n]+)["\']?', re.IGNORECASE)
    for match in label_re.finditer(dockerfile_content):
        labels[match.group(1)] = match.group(2)
    return labels
