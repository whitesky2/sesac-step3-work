"""서비스 계층: 아이돌과 일정을 찾고 일정을 등록합니다."""

from typing import Any

from app.core.config import PROFILE_DIR
from app.db import idol_store


def add_image_url(idol: dict[str, Any]) -> dict[str, Any]:
    """프로필 그림이 있으면 그림의 주소를, 없으면 None 을 더합니다."""
    name = idol["image"]
    return {**idol, "image_url": f"/profiles/{name}" if (PROFILE_DIR / name).exists() else None}


def find_idols() -> list[dict[str, Any]]:
    """아이돌을 모두 돌려줍니다."""
    return [add_image_url(idol) for idol in idol_store.find_idols()]


def get_idol(idol_number: int) -> dict[str, Any] | None:
    """아이돌 하나를 돌려줍니다. 없으면 None 입니다."""
    idol = idol_store.get_idol(idol_number)
    return add_image_url(idol) if idol else None


def find_schedules(idol_number: int | None, month: str | None) -> list[dict[str, Any]]:
    """조건에 맞는 일정을 돌려줍니다."""
    return idol_store.find_schedules(idol_number, month)


def add_schedule(idol_number: int, title: str, kind: str, starts_at: str) -> dict[str, Any] | None:
    """일정을 등록합니다. 같은 시각에 일정이 있으면 None 입니다."""
    return idol_store.add_schedule(idol_number, title, kind, starts_at)
