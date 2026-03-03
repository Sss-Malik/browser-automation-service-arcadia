"""
Database engine and session factory.

Uses SQLAlchemy async engine with aiomysql for non-blocking MySQL access.
Connection pool is tuned for Celery workers: small pool_size per worker
process, with overflow to handle burst traffic.
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

engine = create_async_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=False,
)

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

Base = declarative_base()


async def get_session() -> AsyncSession:
    """Dependency / context manager for obtaining a DB session."""
    async with AsyncSessionLocal() as session:
        yield session


async def close_engine() -> None:
    """Graceful shutdown — call on app/worker teardown."""
    await engine.dispose()
