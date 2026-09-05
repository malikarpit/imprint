"""IMPRINT-1 core exception hierarchy.

Exceptions in the core are intentionally typed so callers can distinguish
invalid user data, invariant violations, unsupported protocol features, and
operational failures without relying on message parsing.
"""

from __future__ import annotations


class ImprintError(Exception):
    """Base class for all controlled IMPRINT errors."""


class ValidationError(ImprintError):
    """Input object or field failed schema/semantic validation."""


class InvariantViolation(ImprintError):
    """An internal or externally requested state violates a protocol invariant."""


class UnsupportedFeatureError(ImprintError):
    """The requested operation is not supported by this implementation/profile."""


class IdentityError(ImprintError):
    """Identity-related operation failed."""


class ProjectError(ImprintError):
    """Project lifecycle or project-state operation failed."""


class ArtifactError(ImprintError):
    """Artifact lifecycle or artifact-state operation failed."""


class ManifestError(ImprintError):
    """Manifest construction or validation failed."""


class CanonicalizationError(ImprintError):
    """Canonical representation could not be constructed safely."""


class DuplicateIdentifierError(ImprintError):
    """A supposedly unique identifier already exists."""


class NotFoundError(ImprintError):
    """A referenced object was not found."""


class PolicyError(ImprintError):
    """A policy cannot be applied or violates protocol constraints."""


class CryptoError(ImprintError):
    """Cryptographic operation failed."""


class VaultError(ImprintError):
    """Vault storage or secret management operation failed."""


class RegistryError(ImprintError):
    """Registry operation failed."""


class VerificationError(ImprintError):
    """Verification engine encountered an unrecoverable condition."""
