"""서비스 폴더와 앱 데이터 파일 경로입니다."""

from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = SERVICE_DIR / "data"
DB_PATH = SERVICE_DIR / "idol.db"
IDOLS_JSON_PATH = DATA_DIR / "idols.json"
SCHEDULES_JSON_PATH = DATA_DIR / "schedules.json"
PROFILES_DIR = DATA_DIR / "profiles"

MANAGER_USERNAME = "manager"
MANAGER_PASSWORD = "manager1234"
ACCESS_TOKEN_TTL_SECONDS = 60 * 60
