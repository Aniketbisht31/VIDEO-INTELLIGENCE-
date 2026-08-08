"""User repository."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.base import Repository


class UserRepository(Repository[User]):
    """Persist and retrieve users."""

    async def get_by_email(self, email: str) -> User | None:
        """Fetch a user by email."""
        return await self.session.scalar(select(User).where(User.email == email))

    async def get_by_id(self, user_id: int) -> User | None:
        """Fetch a user by id."""
        return await self.session.get(User, user_id)
