"""IMPRINT-1 XML format utilities."""

from __future__ import annotations

import defusedxml.ElementTree as ET
from typing import Optional


def extract_xml_imprint_tags(xml_content: str) -> dict[str, str]:
    """Extract <imprint:*> or <meta name="imprint-*"> style tags from XML."""
    result: dict[str, str] = {}
    try:
        root = ET.fromstring(xml_content)
        for elem in root.iter():
            tag_name = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
            if "imprint" in tag_name.lower():
                result[tag_name] = (elem.text or "").strip()
            # Also check attributes
            for attr_name, attr_val in elem.attrib.items():
                if "imprint" in attr_name.lower():
                    result[attr_name] = attr_val
    except Exception:
        pass
    return result
