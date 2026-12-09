from uuid import UUID, uuid4
from dataclasses import asdict
import json

from src.application.ports.user_profile_protocol import UserProfileProtocol
from src.application.commands.create_user_profile import CreateUserProfile
from src.domain.entities.user_profile import UserProfile
from src.application.errors.user_profile import ProfileNotFoundError

from src.application.ports.unit_of_work import UnitOfWorkProtocol
from src.application.ports.redis_protocol import RedisProtocol


class UserProfileService:
    def __init__(
            self, 
            repository: UserProfileProtocol, 
            unit_of_work: UnitOfWorkProtocol,
            redis: RedisProtocol
        ):
        self.repository = repository
        self.unit_of_work = unit_of_work
        self.redis = redis

    async def get_user_profile(self, user_id: UUID) -> UserProfile:
        cache_key = f'user_profile:{user_id}'
        cached_user = await self.redis.get(cache_key)
        if cached_user is not None:
            cached_data = json.loads(cached_user)
            cached_data['id'] = UUID(cached_data['id'])
            cached_data['user_id'] = UUID(cached_data['user_id'])
            return UserProfile(**cached_data)

        async with self.unit_of_work:
            user_profile = await self.repository.get_user_profile(user_id)

        if user_profile is None:
            raise ProfileNotFoundError(f'Could not found User Profile for user={user_id}')

        payload = json.dumps(asdict(user_profile), default=str)
        await self.redis.set(cache_key, payload)
        return user_profile

    async def create_user_profile(self, data: CreateUserProfile) -> UserProfile:
        user_profile = UserProfile(
            id=uuid4(),
            user_id=data.user_id,
            display_name=data.display_name,
            bio=data.bio,
        )
        async with self.unit_of_work:
            user_profile = await self.repository.create_user_profile(user_profile)

        cache_key = f'user_profile:{user_profile.user_id}'
        payload = json.dumps(asdict(user_profile), default=str)
        await self.redis.set(cache_key, payload)

        return user_profile
