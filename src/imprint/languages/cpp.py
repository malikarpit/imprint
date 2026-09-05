"""IMPRINT-1 C++ language adapter — extends C adapter."""

from __future__ import annotations
import re
from .c import CAdapter, _LINE_COMMENT, _BLOCK_COMMENT, _INCLUDE, _FUNC

_CLASS = re.compile(r"^\s*class\s+(\w+)", re.MULTILINE)
_NAMESPACE = re.compile(r"^\s*namespace\s+(\w+)", re.MULTILINE)


class CppAdapter(CAdapter):
    @property
    def language_id(self) -> str:
        return "cpp"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".cpp", ".cxx", ".cc", ".hpp", ".hxx", ".hh")

    def extract_functions(self, content: str) -> list[str]:
        fns = super().extract_functions(content)
        return fns

    def extract_fingerprint_features(self, content: str) -> list[FingerprintFeatureRaw]:
        from .base import FingerprintFeatureRaw
        features = super().extract_fingerprint_features(content)
        classes = [m.group(1) for m in _CLASS.finditer(content)]
        namespaces = [m.group(1) for m in _NAMESPACE.finditer(content)]
        features.append(FingerprintFeatureRaw(
            feature_id="class_count", family="structural",
            value=len(classes), sample_size=1,
        ))
        features.append(FingerprintFeatureRaw(
            feature_id="namespace_count", family="structural",
            value=len(namespaces), sample_size=1,
        ))
        return features
