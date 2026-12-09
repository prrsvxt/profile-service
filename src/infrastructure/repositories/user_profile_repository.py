from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from src.infrastructure.models.user_profile import UserProfile
from src.infrastructure.mappers.user_profile_mapper import UserProfileMapper
from src.domain.entities.user_profile import UserProfile as DomainUserProfile
from src.application.errors.user_profile import ProfileAlreadyExistsError


class UserProfileRepository:
    def __init__(self, session: AsyncSession, mapper: UserProfileMapper):
        self.session = session
        self.mapper = mapper

    async def get_user_profile(self, user_id: UUID) -> DomainUserProfile | None:
        stmt = select(UserProfile).where(UserProfile.user_id == user_id)
        profile = (await self.session.execute(stmt)).scalar_one_or_none()

        if profile is not None:
            return self.mapper.to_domain(profile)
        return None

    async def create_user_profile(self, profile: DomainUserProfile) -> DomainUserProfile:
        profile = self.mapper.to_model(profile)
        
        try:
            self.session.add(profile)
        except IntegrityError as exc:
            raise ProfileAlreadyExistsError(f'User profile already exists for user={profile.user_id}') from exc

        await self.session.flush()
        return self.mapper.to_domain(profile)
