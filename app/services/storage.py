"""Storage abstraction for video and artifact persistence."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


@dataclass(frozen=True)
class StoredObject:
    """Metadata for a stored object."""

    path: str
    key: str


class LocalStorageService:
    """Local filesystem storage with an interface compatible with object storage later."""

    def __init__(self, root: str, max_upload_mb: int | None = None) -> None:
        self._root = Path(root)
        self._root.mkdir(parents=True, exist_ok=True)
        self._max_bytes = max_upload_mb * 1024 * 1024 if max_upload_mb is not None else None

    async def save_upload(self, upload: UploadFile, prefix: str) -> StoredObject:
        """Persist an uploaded file under a unique key."""
        object_key = f"{prefix}/{uuid4().hex}_{upload.filename}"
        destination = self._root / object_key
        destination.parent.mkdir(parents=True, exist_ok=True)
        contents = await upload.read()
        if self._max_bytes is not None and len(contents) > self._max_bytes:
            raise ValueError("Uploaded file exceeds configured limit")
        destination.write_bytes(contents)
        return StoredObject(path=str(destination), key=object_key)
