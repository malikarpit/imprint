"""IMPRINT-1 platform utilities.

OS detection, file-permission management, and macOS Keychain availability
checks per KEY-MANAGEMENT.md §10–§11.
"""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path


def is_macos() -> bool:
    """Return True on macOS (Darwin)."""
    return sys.platform == "darwin"


def is_linux() -> bool:
    return sys.platform.startswith("linux")


def is_windows() -> bool:
    return sys.platform == "win32"


def set_private_dir_permissions(path: Path) -> None:
    """Set directory permissions to 0700 (owner-only, KEY-MANAGEMENT.md §10)."""
    path.chmod(stat.S_IRWXU)


def set_private_file_permissions(path: Path) -> None:
    """Set file permissions to 0600 (owner read/write, KEY-MANAGEMENT.md §10)."""
    path.chmod(stat.S_IRUSR | stat.S_IWUSR)


def ensure_private_directory(path: Path) -> Path:
    """Create a directory with private permissions if it does not exist."""
    path.mkdir(parents=True, exist_ok=True)
    set_private_dir_permissions(path)
    return path


def check_permissions(path: Path) -> bool:
    """Return True if *path* has restrictive permissions (no group/other access)."""
    if is_windows():
        return True  # Windows ACLs are separate; skip POSIX check.
    st = path.stat()
    mode = stat.S_IMODE(st.st_mode)
    # No group or other bits should be set.
    return (mode & (stat.S_IRWXG | stat.S_IRWXO)) == 0


def keychain_available() -> bool:
    """Return True if a macOS Keychain provider is available."""
    if not is_macos():
        return False
    try:
        import keyring  # noqa: F401
        return True
    except ImportError:
        return False
