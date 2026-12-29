"""서비스 설정과 앱 데이터 파일 경로입니다."""

import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

SERVICE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = SERVICE_DIR / "data"
DB_PATH = SERVICE_DIR / "idol.db"
IDOLS_JSON_PATH = DATA_DIR / "idols.json"
SCHEDULES_JSON_PATH = DATA_DIR / "schedules.json"
PROFILES_DIR = DATA_DIR / "profiles"

MANAGER_USERNAME = "manager"
MANAGER_PASSWORD = "manager1234"
ACCESS_TOKEN_TTL_SECONDS = 60 * 60


def _find_env_file() -> Path | None:
    """현재 폴더부터 상위 폴더를 올라가며 .env 위치만 찾습니다."""
    for parent in Path(__file__).resolve().parents:
        candidate = parent / ".env"
        if candidate.is_file():
            return candidate
    return None


class Settings(BaseSettings):
    """에이전트와 Codex CLI에 필요한 비밀·시간 설정입니다."""

    model_config = SettingsConfigDict(
        env_file=_find_env_file(), env_file_encoding="utf-8", extra="ignore"
    )

    upstage_api_key: str
    codex_timeout_seconds: int = 180


def codex_home() -> Path:
    """Codex CLI의 이미지 출력 위치를 돌려줍니다."""
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
