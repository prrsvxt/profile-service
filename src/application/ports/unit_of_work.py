from typing import Protocol


class UnitOfWorkProtocol(Protocol):
    async def __aenter__(self):
        ...

    async def __aexit__(self, exc_type, exc, tb):
        ...