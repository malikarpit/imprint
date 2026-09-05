"""IMPRINT-1 core domain package.

Re-exports the fundamental domain types.
"""

from .artifact import (
    ArtifactIdentity,
    ArtifactLineageEvent,
    ArtifactOrigin,
    ArtifactStatus,
    ArtifactVersion,
    LineageType,
)
from .exceptions import (
    ArtifactError,
    CanonicalizationError,
    CryptoError,
    DuplicateIdentifierError,
    IdentityError,
    ImprintError,
    InvariantViolation,
    ManifestError,
    NotFoundError,
    PolicyError,
    ProjectError,
    RegistryError,
    UnsupportedFeatureError,
    ValidationError,
    VaultError,
    VerificationError,
)
from .file_id import generate_id, validate_id
from .identity import (
    ContributorRole,
    IdentityLifecycleRecord,
    IdentityPersona,
    IdentityStatus,
    KeyBinding,
    KeyPurpose,
    KeyStatus,
    LifecycleEventType,
    MasterIdentity,
    PublicKeyReference,
    RootIdentity,
    Visibility,
)
from .manifest import (
    ArtifactBinding,
    DigestScope,
    InclusionPolicy,
    Manifest,
    ManifestType,
)
from .policy import (
    ConfirmationLevel,
    MarkerClass,
    PolicyConfig,
    ProfileName,
    VerificationLevel,
    load_profile_defaults,
    resolve_policy,
)
from .project import (
    Contributor,
    ProjectIdentity,
    ProjectNameRecord,
    ProjectStatus,
)

__all__ = [
    # exceptions
    "ImprintError",
    "ValidationError",
    "InvariantViolation",
    "UnsupportedFeatureError",
    "IdentityError",
    "ProjectError",
    "ArtifactError",
    "ManifestError",
    "CanonicalizationError",
    "DuplicateIdentifierError",
    "NotFoundError",
    "PolicyError",
    "CryptoError",
    "VaultError",
    "RegistryError",
    "VerificationError",
    # identifiers
    "generate_id",
    "validate_id",
    # identity
    "IdentityStatus",
    "Visibility",
    "KeyPurpose",
    "KeyStatus",
    "ContributorRole",
    "PublicKeyReference",
    "KeyBinding",
    "IdentityPersona",
    "LifecycleEventType",
    "IdentityLifecycleRecord",
    "MasterIdentity",
    "RootIdentity",
    # project
    "ProjectStatus",
    "ProjectNameRecord",
    "Contributor",
    "ProjectIdentity",
    # artifact
    "ArtifactStatus",
    "ArtifactOrigin",
    "LineageType",
    "ArtifactLineageEvent",
    "ArtifactVersion",
    "ArtifactIdentity",
    # manifest
    "ManifestType",
    "InclusionPolicy",
    "DigestScope",
    "ArtifactBinding",
    "Manifest",
    # policy
    "ProfileName",
    "ConfirmationLevel",
    "VerificationLevel",
    "MarkerClass",
    "PolicyConfig",
    "load_profile_defaults",
    "resolve_policy",
]
