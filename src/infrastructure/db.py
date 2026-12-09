from sqlalchemy.ext.asyncio import (
    AsyncEngine, 
    AsyncSession, 
    async_sessionmaker, 
    create_async_engine,
)
from fastapi import Request
from collections.abc import AsyncGenerator


def create_engine(postgres_url: str) -> AsyncEngine:
    engine: AsyncEngine = create_async_engine(
        url=postgres_url,
        pool_pre_ping=True,
    )

    return engine


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    SessionFactory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    return SessionFactory