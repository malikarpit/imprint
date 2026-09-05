"""IMPRINT-1 modular marker carriers with precise position tracking.

Source: MARKER-SPEC.md §5, §11.
Provides CommentCarrier, HtmlMetadataCarrier, and JsonMetadataCarrier with line
and column coordinate reporting.
"""

from __future__ import annotations

from dataclasses import dataclass
import html
import json
import re
from typing import Any, Optional, Protocol, runtime_checkable

from .rules import MarkerLevel, MarkerStatus

# Central marker token pattern
_MARKER_TOKEN_RE = re.compile(
    r"IMPRINT-MARKER:([A-Za-z0-9_-]+)=([A-Za-z0-9._:/+=-]+)"
)


@dataclass(frozen=True, slots=True)
class CarrierRecord:
    """An extracted marker with precise source coordinates."""

    marker_id: str
    value: str
    carrier_type: str
    line: int
    column: int
    raw_source: str
    level: MarkerLevel = MarkerLevel.M2_METADATA
    status: MarkerStatus = MarkerStatus.PRESENT


@runtime_checkable
class MarkerCarrier(Protocol):
    """Protocol for encoding and extracting markers in file contents."""

    def encode(self, marker_id: str, value: str) -> str | dict[str, Any]:
        ...

    def extract(self, source: str) -> tuple[CarrierRecord, ...]:
        ...


@dataclass(frozen=True, slots=True)
class CommentCarrier:
    """Carries markers inside code comments with comment prefix (#, //, /*, --)."""

    prefix: str = "#"

    def encode(self, marker_id: str, value: str) -> str:
        if not marker_id.strip() or not value.strip():
            raise ValueError("marker_id and value must not be empty.")
        return f"{self.prefix} IMPRINT-MARKER:{marker_id}={value}"

    def extract(self, source: str) -> tuple[CarrierRecord, ...]:
        records: list[CarrierRecord] = []
        for line_no, line in enumerate(source.splitlines(), start=1):
            for match in _MARKER_TOKEN_RE.finditer(line):
                records.append(
                    CarrierRecord(
                        marker_id=match.group(1),
                        value=match.group(2),
                        carrier_type="comment",
                        line=line_no,
                        column=match.start() + 1,
                        raw_source=line.strip(),
                        level=MarkerLevel.M1_VISIBLE,
                    )
                )
        return tuple(records)


@dataclass(frozen=True, slots=True)
class HtmlMetadataCarrier:
    """Carries markers in HTML <meta> tags."""

    attribute_name: str = "data-imprint"

    def encode(self, marker_id: str, value: str) -> str:
        if not marker_id.strip() or not value.strip():
            raise ValueError("marker_id and value must not be empty.")
        token = f"IMPRINT-MARKER:{marker_id}={value}"
        return f'<meta {self.attribute_name}="true" content="{html.escape(token, quote=True)}">'

    def extract(self, source: str) -> tuple[CarrierRecord, ...]:
        tag_re = re.compile(r"<meta\b([^>]*)>", re.IGNORECASE)
        attr_re = re.compile(r"([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*(['\"])(.*?)\2")
        records: list[CarrierRecord] = []

        for line_no, line in enumerate(source.splitlines(), start=1):
            for tag in tag_re.finditer(line):
                attrs = {
                    name.lower(): value
                    for name, _quote, value in attr_re.findall(tag.group(1))
                }
                if attrs.get(self.attribute_name.lower()) != "true":
                    continue

                marker = _MARKER_TOKEN_RE.search(html.unescape(attrs.get("content", "")))
                if marker is None:
                    continue

                records.append(
                    CarrierRecord(
                        marker_id=marker.group(1),
                        value=marker.group(2),
                        carrier_type="html-meta",
                        line=line_no,
                        column=tag.start() + 1,
                        raw_source=line.strip(),
                        level=MarkerLevel.M2_METADATA,
                    )
                )
        return tuple(records)


@dataclass(frozen=True, slots=True)
class JsonMetadataCarrier:
    """Carries markers in JSON object fields."""

    field: str = "imprint"

    def encode(self, marker_id: str, value: str) -> dict[str, Any]:
        if not marker_id.strip() or not value.strip():
            raise ValueError("marker_id and value must not be empty.")
        return {self.field: {"marker_id": marker_id, "value": value}}

    def extract(self, source: str) -> tuple[CarrierRecord, ...]:
        try:
            data = json.loads(source)
        except (TypeError, ValueError):
            return ()

        if not isinstance(data, dict):
            return ()

        payload = data.get(self.field)
        if not isinstance(payload, dict):
            return ()

        marker_id = payload.get("marker_id")
        value = payload.get("value")
        if not isinstance(marker_id, str) or not isinstance(value, str):
            return ()

        return (
            CarrierRecord(
                marker_id=marker_id,
                value=value,
                carrier_type="json-field",
                line=1,
                column=1,
                raw_source=self.field,
                level=MarkerLevel.M2_METADATA,
            ),
        )
