from contextlib import asynccontextmanager
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from src.app.Core.config import setting

import redis.asyncio as redis

DATABASE_URL= str(setting.ASYNC_DB_URI)
POLL_SIZE= setting.pool_size

#postgreql

async_engine= create_async_engine(
    url= DATABASE_URL,
    echo= True,
    POLL_SIZE= POLL_SIZE,
    max_overflow= 20,
    pool_timeout= 30,
    pool_recycle= 1800,
    pool_pre_ping= True,
    future= True
)

async_session_factory= sessionmaker(
    bind= async_engine,
    class_= AsyncSession,
    expire_on_commit= False,
    autoflush= False,
    future= True
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close

async def init_db() -> None:
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

#redis 

REDIS_URL= setting.REDIS_URL

#redis client
redis_client= redis.Redis(
    host= setting.REDIS_HOST,
    port= int(setting.REDIS_PORT),
    decode_responses= True,
    socket_connect_timeout= 5, #praformance
    socket_timeout= 5,
    retry_on_timeout= True, #auto retry
    health_check_interval= 30 #health_check
)

#redis dependency
async def get_redis() -> AsyncGenerator[redis.Redis, None]:
    try:
        yield redis_client
    finally:
        pass

#redis cunnection chake
async def chake_redis_cunnection() -> bool:
    try:
        await redis_client.ping()
        return True
    except Exception:
        return False

#close redis
async def close_redis() -> None:
    await redis_client.close()

#life spam
@asynccontextmanager
async def life_spam(app):

    #starting
    await init_db()
    redis_ok= await chake_redis_cunnection() 
    if redis_ok:
        print("redis connected")
    else:
        print("redis connection faild")
    print("postgresql connected")
    yield

    #shut down
    await close_redis()
    await async_engine.dispose()
    print("database connection close")