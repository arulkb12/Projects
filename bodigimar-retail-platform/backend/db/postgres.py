# -*- coding: utf-8 -*-
import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.exc import OperationalError

from config.settings import settings

logger = logging.getLogger(__name__)

engine = create_async_engine(
    settings.postgres_dsn,
    echo=False,
    pool_pre_ping=True,
    connect_args={"server_settings": {"client_encoding": "utf8"}},
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    from models.db_models import Base

    retries = 3
    delay = 2

    for attempt in range(1, retries + 1):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("[DB] PostgreSQL tables created / verified.")
            return
        except OperationalError as e:
            logger.warning(f"[DB] Connection attempt {attempt}/{retries} failed: {e}")
            if attempt < retries:
                await asyncio.sleep(delay)
            else:
                logger.error("[DB] Failed to initialise PostgreSQL after 3 attempts.")
                raise
