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


def find_next_schedule(
    connection: sqlite3.Connection, idol_id: int, now: str
) -> sqlite3.Row | None:
    """해당 아이돌의 가장 가까운 미래 일정을 찾습니다."""
    return connection.execute(
        """SELECT schedule_id, idol_id, title, kind, starts_at
           FROM schedules
           WHERE idol_id = ? AND starts_at >= ?
           ORDER BY starts_at, schedule_id LIMIT 1""",
        (idol_id, now),
    ).fetchone()


def create_schedule(
    connection: sqlite3.Connection,
    idol_id: int,
    title: str,
    kind: str,
    starts_at: str,
) -> dict[str, int | str] | None:
    """일정을 추가합니다. 같은 아이돌의 같은 시각이면 None을 돌려줍니다."""
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO schedules (idol_id, title, kind, starts_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(idol_id, starts_at) DO NOTHING
            """,
            (idol_id, title, kind, starts_at),
        )
        if cursor.rowcount == 0:
            return None
        row = connection.execute(
            """
            SELECT schedule_id, idol_id, title, kind, starts_at
            FROM schedules
            WHERE schedule_id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()
    return dict(row)
