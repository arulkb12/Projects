# -*- coding: utf-8 -*-
import json
import logging
import redis.asyncio as aioredis

from config.settings import settings

logger = logging.getLogger(__name__)

_redis_pool = None

DEFAULT_TTL = 3600  # 1 hour


def _job_status_key(job_id: str) -> str:
    return f"bodigimar:job:{job_id}:status"


def _job_data_key(job_id: str) -> str:
    return f"bodigimar:job:{job_id}:data"


async def get_redis():
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.ConnectionPool.from_url(
            settings.redis_url,
            decode_responses=True,
            max_connections=20,
        )
    client = aioredis.Redis(connection_pool=_redis_pool)
    try:
        yield client
    finally:
        await client.aclose()


async def set_job_status(redis_client, job_id: str, status: str) -> None:
    key = _job_status_key(job_id)
    await redis_client.set(key, status, ex=DEFAULT_TTL)
    logger.debug(f"[Redis] Job {job_id} status set to: {status}")


async def get_job_status(redis_client, job_id: str) -> str | None:
    key = _job_status_key(job_id)
    return await redis_client.get(key)


async def set_job_data(redis_client, job_id: str, data: dict) -> None:
    key = _job_data_key(job_id)
    await redis_client.set(key, json.dumps(data, ensure_ascii=False), ex=DEFAULT_TTL)


async def get_job_data(redis_client, job_id: str) -> dict | None:
    key = _job_data_key(job_id)
    raw = await redis_client.get(key)
    if raw:
        return json.loads(raw)
    return None
