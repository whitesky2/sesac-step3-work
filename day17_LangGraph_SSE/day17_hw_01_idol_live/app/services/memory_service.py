"""회원별 아이돌 메모 조회와 삭제를 담당합니다."""

import sqlite3
from typing import Any

from app.db import memory_store


def read_memories(
    connection: sqlite3.Connection, user_id: int, idol_id: int
) -> list[dict[str, Any]]:
    return [
        {
            "memory_id": row["memory_id"],
            "content": row["content"],
            "created_at": row["created_at"],
        }
        for row in memory_store.find_memories(connection, user_id, idol_id)
    ]


def delete_memory(
    connection: sqlite3.Connection, memory_id: int, user_id: int, idol_id: int
) -> bool:
    return memory_store.delete_memory(connection, memory_id, user_id, idol_id)
