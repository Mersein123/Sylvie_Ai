from functools import lru_cache
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings

_ENCRYPTED_PREFIX = "fernet:v1:"


@lru_cache(maxsize=1)
def _fernet() -> Fernet:
    key_path = Path(settings.CREDENTIALS_ENCRYPTION_KEY_FILE)
    try:
        key = key_path.read_bytes().strip()
    except OSError as exc:
        raise RuntimeError(
            f"Credential encryption key is unavailable at {key_path}"
        ) from exc

    try:
        return Fernet(key)
    except (TypeError, ValueError) as exc:
        raise RuntimeError("Credential encryption key is invalid") from exc


def encrypt_secret(value: str | None) -> str | None:
    if value is None:
        return None
    if value.startswith(_ENCRYPTED_PREFIX):
        return value
    encrypted = _fernet().encrypt(value.encode("utf-8")).decode("ascii")
    return f"{_ENCRYPTED_PREFIX}{encrypted}"


def decrypt_secret(value: str | None) -> str | None:
    if value is None:
        return None
    if not value.startswith(_ENCRYPTED_PREFIX):
        raise ValueError("Refusing to use an unencrypted stored credential")
    try:
        return _fernet().decrypt(value[len(_ENCRYPTED_PREFIX):].encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeDecodeError) as exc:
        raise ValueError("Stored credential cannot be decrypted") from exc


def clear_encryption_key_cache() -> None:
    _fernet.cache_clear()
