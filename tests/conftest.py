from testcontainers.community.redis import RedisContainer
from testcontainers.community.postgres import PostgresContainer
from redis import asyncio as redis
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession, create_async_engine
from sqlalchemy import text
import pytest_asyncio
from alembic.config import Config
from alembic import command
import asyncio
import os


@pytest_asyncio.fixture(scope='session', loop_scope='session')
async def async_postgres():
    with PostgresContainer('postgres:14') as postgres:
        yield postgres


@pytest_asyncio.fixture(scope='function', loop_scope='function')
async def run_migrations(async_postgres):
    database_url = (
        f"postgresql+asyncpg://"
        f"{async_postgres.username}:{async_postgres.password}"
        f"@{async_postgres.get_container_host_ip()}:"
        f"{async_postgres.get_exposed_port(5432)}/"
        f"{async_postgres.dbname}"
    )

    database_old_url = os.environ.get('POSTGRES_URL')
    os.environ['POSTGRES_URL'] = database_url

    try:
        alembic_config = Config('alembic.ini')
        await asyncio.to_thread(
            command.upgrade,
            alembic_config,
            'head',
        )
    finally:
        if database_old_url is None:
            os.environ.pop('POSTGRES_URL', None)
        else:
            os.environ['POSTGRES_URL'] = database_old_url



@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def session_factory(async_postgres, run_migrations):
    database_url = (
        f"postgresql+asyncpg://"
        f"{async_postgres.username}:{async_postgres.password}"
        f"@{async_postgres.get_container_host_ip()}:"
        f"{async_postgres.get_exposed_port(5432)}/"
        f"{async_postgres.dbname}"
    )

    engine = create_async_engine(database_url)

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    yield session_factory

    await engine.dispose()


@pytest_asyncio.fixture(scope='function', loop_scope='function', autouse=True)
async def clean_database(session_factory):
    async with session_factory() as session:
        await session.execute(text(
            'TRUNCATE TABLE user_profiles RESTART IDENTITY CASCADE'
        ))
        await session.commit()


@pytest_asyncio.fixture(scope='session', loop_scope='session')
async def async_redis():
    with RedisContainer('redis:7.2-alpine') as redis_container:
        yield redis_container


@pytest_asyncio.fixture(scope='function', loop_scope='function')
async def redis_client(async_redis):
    redis_url = (
        f"redis://{async_redis.get_container_host_ip()}"
        f":{async_redis.get_exposed_port(6379)}/0"
    )

    from src.infrastructure.cache.redis_client import RedisClient

    client = RedisClient(redis.from_url(redis_url), ttl=3600)
    yield client

    await client.redis_client.flushdb()
    await client.close()


@pytest_asyncio.fixture(scope='function', loop_scope='function')
async def app(session_factory, redis_client):
    from src.app import get_app

    application = get_app()
    application.state.session_factory = session_factory
    application.state.redis = redis_client
    yield application


@pytest_asyncio.fixture(scope='function', loop_scope='function')
async def client(app):
    import httpx

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url='http://test',
    ) as async_client:
        yield async_client
