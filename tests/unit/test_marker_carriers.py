"""Tests for marker carrier encoders and extractors with coordinate tracking."""

from imprint.markers.carriers import (
    CarrierRecord,
    CommentCarrier,
    HtmlMetadataCarrier,
    JsonMetadataCarrier,
)
from imprint.markers.rules import MarkerLevel, MarkerStatus


def test_comment_carrier():
    carrier = CommentCarrier(prefix="//")
    encoded = carrier.encode("TEST-MARKER", "alpha123")
    assert encoded == "// IMPRINT-MARKER:TEST-MARKER=alpha123"

    source = (
        "// header\n"
        "// IMPRINT-MARKER:FIRST=v1\n"
        "int x = 1;\n"
        "// IMPRINT-MARKER:SECOND=v2\n"
    )
    records = carrier.extract(source)
    assert len(records) == 2
    assert records[0].marker_id == "FIRST"
    assert records[0].value == "v1"
    assert records[0].line == 2
    assert records[0].column > 0
    assert records[0].carrier_type == "comment"

    assert records[1].marker_id == "SECOND"
    assert records[1].line == 4


def test_html_metadata_carrier():
    carrier = HtmlMetadataCarrier()
    encoded = carrier.encode("HTML-M", "web-val")
    assert 'data-imprint="true"' in encoded
    assert 'IMPRINT-MARKER:HTML-M=web-val' in encoded

    html_source = (
        "<!DOCTYPE html>\n"
        "<html>\n"
        "<head>\n"
        '  <meta data-imprint="true" content="IMPRINT-MARKER:HTML-01=val01">\n'
        "</head>\n"
    )
    records = carrier.extract(html_source)
    assert len(records) == 1
    assert records[0].marker_id == "HTML-01"
    assert records[0].value == "val01"
    assert records[0].line == 4
    assert records[0].carrier_type == "html-meta"


def test_json_metadata_carrier():
    carrier = JsonMetadataCarrier()
    encoded = carrier.encode("JSON-M", "cfg-val")
    assert "imprint" in encoded
    assert encoded["imprint"]["marker_id"] == "JSON-M"

    raw_json = '{\n  "name": "my-app",\n  "imprint": {\n    "marker_id": "JSON-REC",\n    "value": "123"\n  }\n}'
    records = carrier.extract(raw_json)
    assert len(records) == 1
    assert records[0].marker_id == "JSON-REC"
    assert records[0].value == "123"
    assert records[0].carrier_type == "json-field"
