"""Async SQLAlchemy database session management."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from api_gateway.config import settings


class Base(DeclarativeBase):
    pass


connect_args: dict = {}
if settings.database_ssl_mode in ("require", "verify-full", "verify-ca"):
    connect_args["ssl"] = True

engine = create_async_engine(
    settings.database_url,
    echo=settings.api_debug,
    connect_args=connect_args,
)

async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
