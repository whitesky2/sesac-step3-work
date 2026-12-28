"""회원 소유 메모의 SQL을 담당합니다."""

import sqlite3
from datetime import datetime


def find_memories(
    connection: sqlite3.Connection, user_id: int, idol_id: int
) -> list[sqlite3.Row]:
    return connection.execute(
        """
        SELECT memory_id, content, created_at
        FROM memories
        WHERE user_id = ? AND idol_id = ?
        ORDER BY created_at, memory_id
        """,
        (user_id, idol_id),
    ).fetchall()


def create_memory(
    connection: sqlite3.Connection, user_id: int, idol_id: int, content: str
) -> dict[str, int | str]:
    """현재 회원과 아이돌에 한정해 메모를 추가합니다."""
    created_at = datetime.now().isoformat(timespec="seconds")
    with connection:
        cursor = connection.execute(
            """INSERT INTO memories (user_id, idol_id, content, created_at)
               VALUES (?, ?, ?, ?)""",
            (user_id, idol_id, content, created_at),
        )
    return {"memory_id": cursor.lastrowid, "content": content, "created_at": created_at}


def delete_memory(
    connection: sqlite3.Connection, memory_id: int, user_id: int, idol_id: int
) -> bool:
    with connection:
        cursor = connection.execute(
            """
            DELETE FROM memories
            WHERE memory_id = ? AND user_id = ? AND idol_id = ?
            """,
            (memory_id, user_id, idol_id),
        )
    return cursor.rowcount == 1
