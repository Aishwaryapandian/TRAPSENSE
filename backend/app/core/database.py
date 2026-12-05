from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings
from app.core.logging import logger


class Base(DeclarativeBase):
    """Base declarative class for all SQLAlchemy ORM models."""
    pass


# Database engine and session factory singletons
_engine: Optional[AsyncEngine] = None
_session_maker: Optional[async_sessionmaker[AsyncSession]] = None


def get_engine() -> Optional[AsyncEngine]:
    """Lazily initialize and return the async engine."""
    global _engine
    if _engine is None and settings.DATABASE_URL:
        try:
            # Handle SQLite-specific connect args
            connect_args = {}
            if settings.DATABASE_URL.startswith("sqlite"):
                connect_args = {"check_same_thread": False}

            _engine = create_async_engine(
                settings.DATABASE_URL,
                echo=False,
                future=True,
                connect_args=connect_args,
            )
        except Exception as exc:
            logger.warning("Database engine initialization failed: %s", exc)
            return None
    return _engine


def get_session_maker() -> Optional[async_sessionmaker[AsyncSession]]:
    """Lazily initialize and return sessionmaker."""
    global _session_maker
    if _session_maker is None:
        engine = get_engine()
        if engine:
            _session_maker = async_sessionmaker(
                bind=engine,
                class_=AsyncSession,
                expire_on_commit=False,
            )
    return _session_maker


async def init_db() -> None:
    """Initialize database tables defined in metadata."""
    engine = get_engine()
    if engine:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables initialized successfully.")


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding async database sessions."""
    session_maker = get_session_maker()
    if session_maker is None:
        raise RuntimeError("Database engine is not initialized.")

    async with session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
