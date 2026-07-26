from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine
from app.models.query import Base

from app.routers.auth import router as auth_router
from app.routers.ping import router as ping_router
from app.routers.query import router as query_router
from app.routers.result import router as result_router
from app.routers.history import router as history_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()
app = FastAPI(lifespan=lifespan)

app.include_router(auth_router)
app.include_router(ping_router)
app.include_router(query_router)
app.include_router(result_router)
app.include_router(history_router)