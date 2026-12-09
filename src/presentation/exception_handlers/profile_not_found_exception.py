import logging

from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.application.errors.user_profile import ProfileNotFoundError


logger = logging.getLogger(__name__)


async def profile_not_found_exception_handler(
        request: Request,
        exc: ProfileNotFoundError,
) -> JSONResponse:
    logger.warning(
        'User profile not found: method=%s path=%s message=%s',
        request.method,
        request.url.path,
        str(exc),
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"error": exc.__class__.__name__, "message": str(exc), "path": request.url.path},
    )
