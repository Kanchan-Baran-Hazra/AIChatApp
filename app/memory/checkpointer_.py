from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import ConnectionPool,AsyncConnectionPool
from dotenv import load_dotenv
import os

load_dotenv()

db_url=os.getenv('DB_URI')

class getCheckpointer:

    @staticmethod
    def get_RamMemory_memory() -> MemorySaver:
        """
        Connects to Dsystem Ram and returns the LangGraph checkpointer.
        Also ensures the required history tables exist untill program stop exicution.
        """
        checkpointer = MemorySaver()
        
        return checkpointer
    
    @staticmethod
    async def get_postgress_memory(db_url:str=db_url) -> AsyncPostgresSaver:
        """
        Connects to Docker Postgres and returns the LangGraph checkpointer.
        Also ensures the required history tables exist.
        """
        # 1. Open a dedicated connection pool that stays alive
        pool = AsyncConnectionPool(conninfo=db_url, max_size=5, open=False)
        await pool.open()  # Manually open the pool connection
        
        checkpointer=AsyncPostgresSaver(pool)
        # 2. Ensure tables are created (safe to call multiple times)
        await checkpointer.setup()
        
        return checkpointer
    