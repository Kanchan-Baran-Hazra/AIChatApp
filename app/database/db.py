from sqlmodel import create_engine
from sqlalchemy.ext.asyncio import AsyncEngine
from ..core.config import Config
from sqlalchemy.orm import DeclarativeBase,sessionmaker
from sqlalchemy.ext.asyncio.session import AsyncSession
import ssl
import os

ssl_context=ssl.create_default_context(cafile=os.path.join(os.path.dirname(__file__),"..", "core", "certs", 'tidb_ca.pem'))

class Base(DeclarativeBase):
    pass

engine=AsyncEngine(
    create_engine(
        url=Config.TIDB_URI,
        # echo=True,
        connect_args={
            "ssl": ssl_context
        }
    )
)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async_sessionmaker=sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_db():
    async with async_sessionmaker() as session:
        yield session