"""일정 SQL 조회를 담당합니다."""

import sqlite3


def find_schedules(
    connection: sqlite3.Connection, idol_id: int | None, month: str | None
) -> list[sqlite3.Row]:
    """선택한 아이돌·달 필터로 일정을 시간순 조회합니다."""
    conditions: list[str] = []
    values: list[int | str] = []
    if idol_id is not None:
        conditions.append("idol_id = ?")
        values.append(idol_id)
    if month is not None:
        conditions.append("substr(starts_at, 1, 7) = ?")
        values.append(month)

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    query = f"""
        SELECT schedule_id, idol_id, title, kind, starts_at
        FROM schedules
        {where}
        ORDER BY starts_at, schedule_id
    """
    return connection.execute(query, values).fetchall()
