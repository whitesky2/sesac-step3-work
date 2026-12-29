"""공용: 한국의 지금 시각입니다."""

from datetime import datetime
from zoneinfo import ZoneInfo


def korea_now() -> str:
    """한국의 지금 시각을 2026-12-28T16:00 형식으로 돌려줍니다."""
    return datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%dT%H:%M")
