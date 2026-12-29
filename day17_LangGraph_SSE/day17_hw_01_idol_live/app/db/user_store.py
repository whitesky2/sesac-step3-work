"""회원과 Bearer 세션의 SQL을 담당합니다."""

import sqlite3


def find_user_by_username(connection: sqlite3.Connection, username: str) -> sqlite3.Row | None:
    return connection.execute(
        """
        SELECT user_id, username, password_hash, nickname, role
        FROM users
        WHERE username = ?
        """,
        (username,),
    ).fetchone()


def create_user(
    connection: sqlite3.Connection,
    username: str,
    password_hash: str,
    nickname: str,
    role: str,
) -> int:
    cursor = connection.execute(
        """
        INSERT INTO users (username, password_hash, nickname, role)
        VALUES (?, ?, ?, ?)
        """,
        (username, password_hash, nickname, role),
    )
    return int(cursor.lastrowid)


def find_user_by_id(connection: sqlite3.Connection, user_id: int) -> sqlite3.Row | None:
    return connection.execute(
        """
        SELECT user_id, username, nickname, role
        FROM users
        WHERE user_id = ?
        """,
        (user_id,),
    ).fetchone()


def create_session(
    connection: sqlite3.Connection, token_hash: str, user_id: int, expires_at: int
) -> None:
    with connection:
        connection.execute("DELETE FROM sessions WHERE expires_at <= unixepoch()")
        connection.execute(
            """
            INSERT INTO sessions (token_hash, user_id, expires_at)
            VALUES (?, ?, ?)
            """,
            (token_hash, user_id, expires_at),
        )


def find_user_by_session(
    connection: sqlite3.Connection, token_hash: str, now: int
) -> sqlite3.Row | None:
    return connection.execute(
        """
        SELECT users.user_id, users.username, users.nickname, users.role
        FROM sessions
        JOIN users ON users.user_id = sessions.user_id
        WHERE sessions.token_hash = ? AND sessions.expires_at > ?
        """,
        (token_hash, now),
    ).fetchone()
