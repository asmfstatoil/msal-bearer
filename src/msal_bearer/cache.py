"""Reusable MSAL token-cache persistence."""

from __future__ import annotations

import os
import stat
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from msal_extensions import PersistedTokenCache


def create_token_cache(
    location: str | os.PathLike[str], *, allow_unencrypted: bool = False
) -> PersistedTokenCache:
    """Create an encrypted cache, optionally allowing a plaintext fallback.

    The plaintext file can contain refresh tokens. On POSIX it is created or
    restricted to mode 0600; use a trusted, private directory. Existing files
    are not converted between encrypted and plaintext formats.

    Args:
        location: Path to the cache file.
        allow_unencrypted: Permit plaintext if encrypted persistence cannot
            initialize. Defaults to False.

    Returns:
        A cross-process MSAL persisted token cache.

    Raises:
        ImportError or RuntimeError: Encryption is unavailable and plaintext
            was not permitted.
        OSError: The cache location cannot be secured or initialized.
    """
    from msal_extensions import (
        FilePersistence,
        PersistedTokenCache,
        build_encrypted_persistence,
    )

    if not isinstance(allow_unencrypted, bool):
        raise TypeError("allow_unencrypted must be a bool")
    raw_path = os.fspath(location)
    if not raw_path:
        raise ValueError("Cache location must not be empty")
    path = os.path.abspath(os.path.expanduser(raw_path))
    try:
        persistence = build_encrypted_persistence(path)
    except (ImportError, RuntimeError):
        if not allow_unencrypted:
            raise
        if os.name == "posix":
            _secure_plaintext_file(path)
        persistence = FilePersistence(path)
    return PersistedTokenCache(persistence)


def _secure_plaintext_file(path: str) -> None:
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    flags = os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
    descriptor = os.open(path, flags, 0o600)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise OSError("Token cache must be a regular file without hard links")
        if info.st_uid != os.geteuid():
            raise PermissionError("Token cache must be owned by the current user")
        os.fchmod(descriptor, 0o600)
    finally:
        os.close(descriptor)
