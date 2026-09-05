"""IMPRINT — Personal Engineering Identity & Attribution Framework.

Protocol: IMPRINT-1
"""

from .version import (
    CANONICALIZATION_PROFILE,
    IMPLEMENTATION_VERSION,
    PROTOCOL_VERSION,
    SCHEMA_VERSION,
)

__version__ = IMPLEMENTATION_VERSION

__all__ = [
    "__version__",
    "PROTOCOL_VERSION",
    "IMPLEMENTATION_VERSION",
    "SCHEMA_VERSION",
    "CANONICALIZATION_PROFILE",
]
