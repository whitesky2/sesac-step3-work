"""회원 소유 메모의 SQL을 담당합니다."""

import sqlite3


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
