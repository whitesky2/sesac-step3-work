"""매니저 전용 일정 등록 흐름을 담당합니다."""

import sqlite3
from typing import Any

from app.db import idol_store, schedule_store


def create_schedule(
    connection: sqlite3.Connection,
    idol_id: int,
    title: str,
    kind: str,
    starts_at: str,
) -> tuple[str, dict[str, Any] | None]:
    """아이돌 존재 여부와 일정 충돌을 확인해 일정을 등록합니다."""
    if idol_store.find_idol(connection, idol_id) is None:
        return "idol_missing", None

    schedule = schedule_store.create_schedule(
        connection,
        idol_id=idol_id,
        title=title,
        kind=kind,
        starts_at=starts_at,
    )
    if schedule is None:
        return "schedule_conflict", None
    return "created", schedule
