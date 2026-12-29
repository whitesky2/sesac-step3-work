"""버추얼 아이돌 챗봇 API 의 시작 파일입니다. 실행: uv run uvicorn app.main:app"""

import logging

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import auth, chat, fans, idols, manager
from app.core.config import PHOTO_DIR, PROFILE_DIR
from app.db.idol_store import prepare_database
from app.services.auth_service import ensure_manager

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")
PHOTO_DIR.mkdir(exist_ok=True)  # 아래 app.mount 가 폴더를 찾으므로 먼저 만듭니다


def prepare_service() -> None:
    """앱이 켜질 때 한 번, 요청을 받기 전에 테이블과 샘플 데이터, 매니저 계정을 준비합니다."""
    prepare_database()
    ensure_manager()


app = FastAPI(title="버추얼 아이돌 챗봇", dependencies=[Depends(prepare_service, scope="lifespan")])
app.include_router(idols.router)
app.include_router(auth.router)
app.include_router(fans.router)
app.include_router(manager.router)
app.include_router(chat.router)
app.mount("/profiles", StaticFiles(directory=PROFILE_DIR))
app.mount("/photos", StaticFiles(directory=PHOTO_DIR))
