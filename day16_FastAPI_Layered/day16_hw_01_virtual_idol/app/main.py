"""버추얼 아이돌 API 앱의 시작점입니다."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.agents.registry import create_registry
from app.api import auth, conversations, idols, manager, memories, schedules
from app.core.config import PROFILES_DIR, SERVICE_DIR, Settings
from app.db.connection import open_connection
from app.db.init_db import initialize_database
from app.services.auth_service import ensure_manager_account


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """앱 시작 때 테이블과 초기 데이터를 준비합니다."""
    initialize_database()
    ensure_manager_account()
    settings = Settings()
    connection = open_connection()
    try:
        app.state.agent_registry = create_registry(settings, connection)
    finally:
        connection.close()
    (SERVICE_DIR / "photos").mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="버추얼 아이돌 챗봇 API", lifespan=lifespan)
app.include_router(idols.router)
app.include_router(schedules.router)
app.include_router(auth.router)
app.include_router(memories.router)
app.include_router(conversations.router)
app.include_router(manager.router)
app.mount("/profiles", StaticFiles(directory=PROFILES_DIR), name="profiles")
app.mount(
    "/photos",
    StaticFiles(directory=SERVICE_DIR / "photos", check_dir=False),
    name="photos",
)
