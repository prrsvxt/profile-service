from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy import text

from src.application.commands.create_user_profile import CreateUserProfile
from src.application.errors.user_profile import (
    ProfileAlreadyExistsError,
    ProfileNotFoundError,
)
from src.application.services.user_profile_service import UserProfileService
from src.infrastructure.mappers.user_profile_mapper import UserProfileMapper
from src.infrastructure.persistance.unit_of_work import UnitOfWork
from src.infrastructure.repositories.user_profile_repository import UserProfileRepository


@pytest_asyncio.fixture
async def service(session_factory, redis_client):
    async with session_factory() as session:
        repository = UserProfileRepository(session, UserProfileMapper())
        unit_of_work = UnitOfWork(session)
        yield UserProfileService(repository, unit_of_work, redis_client)


@pytest.mark.asyncio
async def test_create_user_profile(service):
    user_id = uuid4()
    data = CreateUserProfile(
        user_id=user_id,
        display_name='sssss',
        bio='sssss',
    )

    profile = await service.create_user_profile(data)

    assert profile.user_id == user_id
    assert profile.display_name == 'sssss'
    assert profile.bio == 'sssss'


@pytest.mark.asyncio
async def test_get_user_profile(service):
    user_id = uuid4()
    await service.create_user_profile(
        CreateUserProfile(user_id=user_id, display_name='Roma', bio=None)
    )

    profile = await service.get_user_profile(user_id)

    assert profile.user_id == user_id
    assert profile.display_name == 'Roma'


@pytest.mark.asyncio
async def test_get_user_profile_returns_not_found(service):
    with pytest.raises(ProfileNotFoundError):
        await service.get_user_profile(uuid4())


@pytest.mark.asyncio
async def test_get_user_profile_uses_redis_cache(service, redis_client):
    user_id = uuid4()
    await service.create_user_profile(
        CreateUserProfile(user_id=user_id, display_name='Cached profile', bio='Loaded from cache')
    )

    await service.repository.session.execute(
        text('DELETE FROM user_profiles WHERE user_id = :user_id'),
        {'user_id': user_id},
    )
    await service.repository.session.commit()

    profile = await service.get_user_profile(user_id)

    assert profile.user_id == user_id
    assert profile.display_name == 'Cached profile'
    assert await redis_client.get(f'user_profile:{user_id}') is not None


@pytest.mark.asyncio
async def test_create_duplicate_user_profile(service):
    user_id = uuid4()
    data = CreateUserProfile(
        user_id=user_id,
        display_name='Andrew',
        bio=None
    )

    await service.create_user_profile(data)

    with pytest.raises(ProfileAlreadyExistsError):
        await service.create_user_profile(data)
