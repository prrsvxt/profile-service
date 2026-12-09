from fastapi import APIRouter

from src.presentation.api.v1.routes.user_profiles import router as user_profile_router


router = APIRouter(prefix='/v1')
router.include_router(user_profile_router)