from upstash_redis import Redis
from ...core.config import Config
import redis.asyncio as aioredis
from fastapi import HTTPException, status

redis_client: aioredis.Redis | None = None

async def get_redis() -> aioredis.Redis:
    """FastAPI Dependency that hands the active Redis client to routes."""
    if redis_client is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Redis client is not initialized."
        )
    return redis_client

