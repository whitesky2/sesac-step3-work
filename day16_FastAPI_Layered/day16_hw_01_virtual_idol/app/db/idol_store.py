"""아이돌 SQL 조회를 담당합니다."""

import sqlite3


def find_idols(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    """아이돌을 번호 순서로 조회합니다."""
    return connection.execute(
        """
        SELECT idol_id, name, age, image
        FROM idols
        ORDER BY idol_id
        """
    ).fetchall()


def find_idol(connection: sqlite3.Connection, idol_id: int) -> sqlite3.Row | None:
    """아이돌 한 명을 조회하고, 없으면 None을 돌려줍니다."""
    return connection.execute(
        """
        SELECT idol_id, name, image, age, personality, speaking_style,
               world, look, likes, catchphrase
        FROM idols
        WHERE idol_id = ?
        """,
        (idol_id,),
    ).fetchone()
