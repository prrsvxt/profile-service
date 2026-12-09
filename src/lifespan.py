from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy import text
from fastapi import FastAPI
from redis import asyncio as Redis  
import logging

from src.config import Settings
from src.infrastructure.db import create_engine, create_session_factory
from src.infrastructure.cache.redis_client import RedisClient

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    engine: AsyncEngine | None = None

    try:
        logger.info('Application startup started')
        settings = Settings()
        logger.info('Application settings loaded')
        engine = create_engine(settings.postgres_url)
        logger.info('Database engine created')
        session_factory = create_session_factory(engine)
        logger.info('Database session factory created')

        logger.info('Checking database connection')
        async with engine.connect() as session:
            await session.execute(text('SELECT 1'))
        logger.info('Database connection check passed')

        logger.info('Initializing Redis client')
        redis = RedisClient(Redis.from_url(settings.redis_url), ttl=settings.ttl)
        logger.info('Checking Redis connection')
        redis_ping = await redis.ping()
        if not redis_ping:
            raise Exception
        logger.info('Redis connection established')

        app.state.redis = redis
        app.state.settings = settings
        app.state.engine = engine
        app.state.session_factory = session_factory

        logger.info('Application startup completed; database connection established')
    except Exception:
        logger.exception('Application startup failed')
        raise

    try:
        yield
    finally:
        logger.info('Application shutdown started')
        await engine.dispose()
        logger.info('Database engine disposed')
