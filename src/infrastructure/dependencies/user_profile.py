from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from src.infrastructure.dependencies.database import get_session
from src.infrastructure.repositories.user_profile_repository import UserProfileRepository
from src.infrastructure.mappers.user_profile_mapper import UserProfileMapper
from src.application.services.user_profile_service import UserProfileService
from src.infrastructure.persistance.unit_of_work import UnitOfWork
from src.application.ports.redis_protocol import RedisProtocol


def get_user_profile_repository(
        session: AsyncSession = Depends(get_session),
) -> UserProfileRepository:
    mapper = UserProfileMapper()
    return UserProfileRepository(session, mapper)

GetUserProfileRepository = Annotated[
    UserProfileRepository,
    Depends(get_user_profile_repository)
]

def get_user_profile_unit_of_work(
        session: AsyncSession = Depends(get_session)
) -> UnitOfWork:
    return UnitOfWork(session)

GetUserProfileUnitOfWork = Annotated[
    UnitOfWork,
    Depends(get_user_profile_unit_of_work)
]


def get_redis(request: Request) -> RedisProtocol:
    return request.app.state.redis


GetRedis = Annotated[
    RedisProtocol,
    Depends(get_redis)
]


def get_user_profile_service(
        repository: GetUserProfileRepository,
        unit_of_work: GetUserProfileUnitOfWork,
        redis: GetRedis,
) -> UserProfileService:
    return UserProfileService(repository, unit_of_work, redis)

GetUserProfileService = Annotated[
    UserProfileService,
    Depends(get_user_profile_service)
]
