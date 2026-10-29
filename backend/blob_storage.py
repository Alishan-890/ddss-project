"""Small server-side adapter for Vercel Blob private storage."""

import os
from typing import Optional


class BlobStorageError(RuntimeError):
    """Raised when Vercel Blob storage is unavailable or rejects an operation."""


def configured() -> bool:
    return bool(
        os.getenv("BLOB_READ_WRITE_TOKEN")
        or os.getenv("VERCEL_BLOB_READ_WRITE_TOKEN")
        or (
            os.getenv("BLOB_STORE_ID")
            and os.getenv("VERCEL_OIDC_TOKEN")
        )
    )


def _client():
    if not configured():
        raise BlobStorageError(
            "Persistent file storage is not configured. Set BLOB_READ_WRITE_TOKEN "
            "on the backend Vercel project."
        )
    try:
        from vercel import blob
    except ImportError as exc:
        raise BlobStorageError(
            "Persistent file storage support is unavailable in this deployment."
        ) from exc
    return blob.sync


def read(pathname: str) -> Optional[bytes]:
    try:
        result = _client().get_blob(pathname, access="private")
    except BlobStorageError:
        raise
    except Exception as exc:
        if exc.__class__.__name__ == "BlobNotFoundError":
            return None
        raise BlobStorageError("Persistent file storage read failed.") from exc
    return result.body


def write(pathname: str, contents: bytes, content_type: str = "application/octet-stream") -> None:
    try:
        _client().put_blob(
            pathname,
            contents,
            access="private",
            content_type=content_type,
            allow_overwrite=True,
        )
    except BlobStorageError:
        raise
    except Exception as exc:
        raise BlobStorageError("Persistent file storage write failed.") from exc


def delete(pathname: str) -> None:
    try:
        _client().delete_blob(pathname)
    except BlobStorageError:
        raise
    except Exception as exc:
        if exc.__class__.__name__ != "BlobNotFoundError":
            raise BlobStorageError("Persistent file storage delete failed.") from exc
