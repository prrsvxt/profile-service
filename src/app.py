import logging
from starlette.responses import JSONResponse
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.lifespan import lifespan
from src.presentation.api.v1.router import router
from src.presentation.exception_handlers.profile_not_found_exception import profile_not_found_exception_handler
from src.presentation.exception_handlers.profile_already_exists_exception import profile_already_exists_exception_handler
from src.application.errors.user_profile import ProfileNotFoundError, ProfileAlreadyExistsError


logger = logging.getLogger(__name__)

def get_app() -> FastAPI:
    try:
        logger.info('Starting application initialization')

        app = FastAPI(
            lifespan=lifespan,
            docs_url='/docs',
            openapi_url='/openapi.json',
            default_response_class=JSONResponse,
        )

        logger.info('FastAPI app instance created')
        app.include_router(router)
        logger.info('API routers registered')

        app.add_exception_handler(
            ProfileNotFoundError,
            profile_not_found_exception_handler,
        )
        app.add_exception_handler(
            ProfileAlreadyExistsError,
            profile_already_exists_exception_handler,
        )
        logger.info('Exception handlers registered')

        logger.info('Configuring middleware')
        app.add_middleware(
            CORSMiddleware,
            allow_origins=['*'],
            allow_credentials=True,
            allow_methods=['*'],
            allow_headers=['*'],
        )
        logger.info('Middleware configured')

        logger.info('Application initialized successfully')
        return app
    except Exception:
        logger.exception('Application startup failed')
        raise
