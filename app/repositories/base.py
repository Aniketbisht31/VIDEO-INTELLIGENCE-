"""Base repository helpers."""

from __future__ import annotations

from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

ModelT = TypeVar("ModelT")


class Repository(Generic[ModelT]):
    """Generic async repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
