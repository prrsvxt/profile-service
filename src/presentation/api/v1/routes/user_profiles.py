from fastapi import APIRouter, status
from uuid import UUID

from src.infrastructure.dependencies.user_profile import GetUserProfileService
from src.presentation.api.v1.schemas.user_profile import UserProfileCreate, UserProfileResponse


router = APIRouter(prefix='/user-profile')

@router.get(
    path='/{user_id}',
    status_code=status.HTTP_200_OK,
    response_model=UserProfileResponse
)
async def get_user_profile(
    user_id: UUID, 
    service: GetUserProfileService
):
    return await service.get_user_profile(user_id)

@router.post(
    '/',
    status_code=status.HTTP_201_CREATED,
    response_model=UserProfileResponse
)
async def create_user_profile(
    data: UserProfileCreate,
    service: GetUserProfileService
):
    return await service.create_user_profile(data)