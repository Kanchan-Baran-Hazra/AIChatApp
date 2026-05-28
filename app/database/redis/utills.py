from .api_redis import get_redis
from datetime import datetime, timezone
import redis.asyncio as aioredis
from fastapi import HTTPException, status,Depends
from ...core.config import Config
from .api_redis import get_redis


async def block_jwt_id(jti: str,exp_timestamp: int) -> None:
    """
    Blocks a specific JTI in Redis. 
    Calculates remaining lifetime so it automatically self-deletes when expired.
    """
    now = int(datetime.now(timezone.utc).timestamp())
    time_to_live = exp_timestamp- now
    
    # If the token is already expired globally, no need to cache it
    if time_to_live <= 0:
        return
    
    redis = await get_redis()
    # Store with a descriptive prefix like 'blacklisted:'
    # ex=time_to_live makes Redis automatically delete it once it's completely useless
    await redis.set(f"blacklisted:{jti}", "true", ex=time_to_live)


async def is_jti_blocked(jti: str) -> bool:
    """
    Checks if a JTI exists in the Redis blocklist.
    Returns True if blocked, False if safe.
    """
    redis = await get_redis()
    status = await redis.get(f"blacklisted:{jti}")
    return status is not None