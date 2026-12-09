import logging

from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.application.errors.user_profile import ProfileAlreadyExistsError


logger = logging.getLogger(__name__)

async def profile_already_exists_exception_handler(
        request: Request,
        exc: ProfileAlreadyExistsError,
) -> JSONResponse:
    logger.warning(
        'User profile already exists: method=%s path=%s message=%s',
        request.method,
        request.url.path,
        str(exc),
    )

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"error": exc.__class__.__name__, "message": str(exc), "path": request.url.path},
    )

    
