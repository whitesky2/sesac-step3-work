"""대화 기록과 사진 요청 횟수의 SQL을 담당합니다."""

import sqlite3


def find_recent(
    connection: sqlite3.Connection, user_id: int, idol_id: int, limit: int = 10
) -> list[sqlite3.Row]:
    rows = connection.execute(
        """
        SELECT message_id, user_message, idol_reply, photo_url, created_at
        FROM conversations
        WHERE user_id = ? AND idol_id = ?
        ORDER BY message_id DESC LIMIT ?
        """,
        (user_id, idol_id, limit),
    ).fetchall()
    return list(reversed(rows))


def find_all(
    connection: sqlite3.Connection, user_id: int, idol_id: int
) -> list[sqlite3.Row]:
    return connection.execute(
        """
        SELECT message_id, user_message, idol_reply, photo_url, created_at
        FROM conversations
        WHERE user_id = ? AND idol_id = ?
        ORDER BY message_id
        """,
        (user_id, idol_id),
    ).fetchall()


def save_turn(
    connection: sqlite3.Connection,
    user_id: int,
    idol_id: int,
    user_message: str,
    idol_reply: str,
    photo_url: str | None,
    created_at: str,
) -> dict[str, int | str | None]:
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO conversations (
                user_id, idol_id, user_message, idol_reply, photo_url, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, idol_id, user_message, idol_reply, photo_url, created_at),
        )
        return {
            "message_id": cursor.lastrowid,
            "user_message": user_message,
            "idol_reply": idol_reply,
            "photo_url": photo_url,
            "created_at": created_at,
        }


def reserve_photo(connection: sqlite3.Connection, user_id: int, day: str) -> bool:
    """하루 최대 세 장 제한을 원자적으로 예약합니다."""
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO photo_usage (user_id, usage_date, count)
            VALUES (?, ?, 1)
            ON CONFLICT(user_id, usage_date) DO UPDATE SET count = count + 1
            WHERE count < 3
            """,
            (user_id, day),
        )
    return cursor.rowcount == 1


def release_photo(connection: sqlite3.Connection, user_id: int, day: str) -> None:
    """생성이 실패한 사진 예약을 돌려놓습니다."""
    with connection:
        connection.execute(
            """UPDATE photo_usage SET count = count - 1
               WHERE user_id = ? AND usage_date = ? AND count > 0""",
            (user_id, day),
        )

