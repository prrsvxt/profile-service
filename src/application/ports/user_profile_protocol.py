from typing import Protocol
from uuid import UUID

from src.domain.entities.user_profile import UserProfile


class UserProfileProtocol(Protocol):
    async def get_user_profile(self, user_id: UUID) -> UserProfile: ...

    async def create_user_profile(self, profile: UserProfile) -> UserProfile: ...