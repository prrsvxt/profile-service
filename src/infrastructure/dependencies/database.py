from fastapi import Request
from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession


async def get_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    SessionFactory = request.app.state.session_factory

    async with SessionFactory() as session:
        yield session