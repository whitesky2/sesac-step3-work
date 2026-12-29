"""일정 조회 흐름을 담당합니다."""

import sqlite3
from typing import Any

from app.db import schedule_store


def read_schedules(
    connection: sqlite3.Connection, idol_id: int | None, month: str | None
) -> list[dict[str, Any]]:
    """DB에서 일정 목록을 읽어 응답 자료로 돌려줍니다."""
    return [
        {
            "schedule_id": row["schedule_id"],
            "idol_id": row["idol_id"],
            "title": row["title"],
            "kind": row["kind"],
            "starts_at": row["starts_at"],
        }
        for row in schedule_store.find_schedules(connection, idol_id, month)
    ]
