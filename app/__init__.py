from fastapi import FastAPI
from contextlib import asynccontextmanager
from .database.db import init_db
from .api.api_test import api_test
from .api.user.routes import user_route
# from .database.redis.api_redis import redis_client
from .database.redis import api_redis as redis_module
from .core.config import Config
import redis.asyncio as aioredis
from .core.middleware import RegisterMiddleware
from .api.trial_email import email_route
from .api.user.oauth import oauth_router
from .api.chats.routes import chat_route

version='v1'

@asynccontextmanager
async def life_span(app:FastAPI):
    print("Server starting...")
    await init_db()

    print("Connecting to Upstash Redis...")
    
    # We assign the connection pool directly into the core/redis.py global variable
    redis_module.redis_client = aioredis.from_url(
        Config.REDIS_URI,
        decode_responses=True,
        health_check_interval=30,
        retry_on_timeout=True
    )
    yield
    print('Server stoped!')
    print("Closing connection to Upstash safely...")
    if redis_module.redis_client:
        await redis_module.redis_client.aclose()

app=FastAPI(
    version=version,
    title="Agentic Chat Bot API",
    description="A simple API to manage ChatBot",
    lifespan=life_span
)

RegisterMiddleware(app)

app.include_router(router=api_test,prefix=f'/api/{version}/test',tags=['API_Test'])
app.include_router(router=user_route,prefix=f'/api/{version}/users',tags=['Users'])
app.include_router(router=oauth_router,prefix=f'/api/{version}/oauth',tags=['Oauth'])
app.include_router(router=email_route,prefix=f'/api/{version}/email',tags=['Email'])
app.include_router(router=chat_route,prefix=f'/api/{version}/chat',tags=['Chat'])