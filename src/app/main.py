from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.app.Core.config import setting
from src.app.Core.db import get_session, init_db
from src.app.Models.model import Product, USER
from src.app.API.v1.api import api_router

@asynccontextmanager
async def server(app:FastAPI):
    print("SERVER STARTING")
    print(setting.ASYNC_DB_URI)
    print(setting.REDIS_URL)
    await init_db()
    get_session()
    yield
    print("SERVER CLOSING")

app= FastAPI(lifespan= server)

app.include_router(api_router, prefix="/v1")
