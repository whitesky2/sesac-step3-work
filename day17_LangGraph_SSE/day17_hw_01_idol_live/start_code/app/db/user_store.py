"""데이터 접근 계층: 회원과 로그인 토큰을 읽고 저장합니다. 메모, 대화, 사진의 fan_number 는 회원 번호(user_number)입니다."""

from typing import Any

from app.db.idol_store import connect, read_rows


def add_user(login_id: str, password_hash: str, nickname: str, role: str) -> bool:
    """회원을 저장합니다. 같은 아이디가 있으면 False 를 돌려줍니다."""
    with connect() as connection:
        cursor = connection.execute("INSERT OR IGNORE INTO users (login_id, password_hash, nickname, role) VALUES (?, ?, ?, ?)", (login_id, password_hash, nickname, role))
        return cursor.rowcount == 1


def find_by_login_id(login_id: str) -> dict[str, Any] | None:
    """아이디로 회원을 찾습니다."""
    return next(iter(read_rows("SELECT * FROM users WHERE login_id = ?", (login_id,))), None)


def add_session(token: str, user_number: int) -> None:
    """발급한 토큰을 저장합니다."""
    with connect() as connection:
        connection.execute("INSERT INTO sessions (token, user_number) VALUES (?, ?)", (token, user_number))


def find_by_token(token: str) -> dict[str, Any] | None:
    """발급한 지 1시간이 지나지 않은 토큰의 주인을 찾습니다."""
    rows = read_rows("SELECT users.* FROM sessions JOIN users ON users.user_number = sessions.user_number WHERE sessions.token = ? AND sessions.created_at > datetime('now', '-1 hour')", (token,))
    return next(iter(rows), None)
