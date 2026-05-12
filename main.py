from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from api.v1 import v1_router
from integrations.redis import init_redis, close_redis
from integrations.rabbitmq import init_rabbitmq, close_rabbitmq


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_redis()
    await init_rabbitmq()
    yield
    await close_rabbitmq()
    await close_redis()


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": settings.APP_NAME}
