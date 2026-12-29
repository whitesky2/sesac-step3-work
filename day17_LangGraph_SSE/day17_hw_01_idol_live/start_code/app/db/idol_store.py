"""데이터 접근 계층: 아이돌, 일정, 메모, 대화, 사진을 SQLite(idol.db)에서 읽고 저장합니다. SQL 은 app/db 폴더에만 둡니다."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from app.core.config import DATA_DIR, SERVICE_DIR

DB_PATH = SERVICE_DIR / "idol.db"
SETUP_SQL = """
CREATE TABLE IF NOT EXISTS idols (idol_number INTEGER PRIMARY KEY, name TEXT, image TEXT, age INTEGER, personality TEXT, speaking_style TEXT, world TEXT, look TEXT, likes TEXT, catchphrase TEXT);
CREATE TABLE IF NOT EXISTS schedules (schedule_number INTEGER PRIMARY KEY, idol_number INTEGER, title TEXT, kind TEXT, starts_at TEXT, UNIQUE (idol_number, starts_at));
CREATE TABLE IF NOT EXISTS users (user_number INTEGER PRIMARY KEY, login_id TEXT UNIQUE, password_hash TEXT, nickname TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_number INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS memos (memo_number INTEGER PRIMARY KEY, fan_number INTEGER, idol_number INTEGER, content TEXT);
CREATE TABLE IF NOT EXISTS messages (message_number INTEGER PRIMARY KEY, fan_number INTEGER, idol_number INTEGER, role TEXT, content TEXT, image_url TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS photos (photo_number INTEGER PRIMARY KEY, fan_number INTEGER, idol_number INTEGER, file_name TEXT, sent_on TEXT);
"""


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    """DB 연결을 열고, 오류 없이 끝나면 저장한 뒤 닫습니다."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def read_rows(sql: str, values: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """SELECT 문을 실행해 행을 딕셔너리로 돌려줍니다."""
    with connect() as connection:
        return [dict(row) for row in connection.execute(sql, values).fetchall()]


def prepare_database() -> None:
    """테이블을 만들고 JSON 의 아이돌과 일정을 넣습니다. 서버가 켜질 때 한 번 실행합니다."""
    idols = json.loads((DATA_DIR / "idols.json").read_text(encoding="utf-8"))
    schedules = json.loads((DATA_DIR / "schedules.json").read_text(encoding="utf-8"))
    with connect() as connection:
        connection.executescript(SETUP_SQL)
        connection.executemany("INSERT OR REPLACE INTO idols VALUES (:idol_number, :name, :image, :age, :personality, :speaking_style, :world, :look, :likes, :catchphrase)", [{**idol, "likes": ", ".join(idol["likes"])} for idol in idols])
        connection.executemany("INSERT OR IGNORE INTO schedules (idol_number, title, kind, starts_at) VALUES (:idol_number, :title, :kind, :starts_at)", schedules)


def find_idols() -> list[dict[str, Any]]:
    """아이돌을 번호 순서로 읽습니다."""
    return read_rows("SELECT * FROM idols ORDER BY idol_number")


def get_idol(idol_number: int) -> dict[str, Any] | None:
    """아이돌 하나를 읽습니다."""
    return next(iter(read_rows("SELECT * FROM idols WHERE idol_number = ?", (idol_number,))), None)


def find_schedules(idol_number: int | None, month: str | None) -> list[dict[str, Any]]:
    """조건에 맞는 일정을 이른 순서로 읽습니다. month 는 2027-01 형식입니다."""
    return read_rows("SELECT * FROM schedules WHERE (? IS NULL OR idol_number = ?) AND (? IS NULL OR substr(starts_at, 1, 7) = ?) ORDER BY starts_at", (idol_number, idol_number, month, month))


def add_schedule(idol_number: int, title: str, kind: str, starts_at: str) -> dict[str, Any] | None:
    """일정을 저장합니다. 같은 아이돌의 같은 시각에 일정이 있으면 저장하지 않고 None 을 돌려줍니다."""
    with connect() as connection:
        cursor = connection.execute("INSERT OR IGNORE INTO schedules (idol_number, title, kind, starts_at) VALUES (?, ?, ?, ?)", (idol_number, title, kind, starts_at))
        number = cursor.lastrowid if cursor.rowcount == 1 else None
    return read_rows("SELECT * FROM schedules WHERE schedule_number = ?", (number,))[0] if number else None


def add_memo(fan_number: int, idol_number: int, content: str) -> None:
    """팬에 대해 기억할 것을 저장합니다."""
    with connect() as connection:
        connection.execute("INSERT INTO memos (fan_number, idol_number, content) VALUES (?, ?, ?)", (fan_number, idol_number, content))


def find_memos(fan_number: int, idol_number: int | None = None) -> list[dict[str, Any]]:
    """한 팬의 메모를 읽습니다."""
    return read_rows("SELECT memo_number, idol_number, content FROM memos WHERE fan_number = ? AND (? IS NULL OR idol_number = ?) ORDER BY memo_number", (fan_number, idol_number, idol_number))


def delete_memo(fan_number: int, memo_number: int) -> bool:
    """그 팬의 메모일 때만 지우고, 지웠는지 돌려줍니다."""
    with connect() as connection:
        return connection.execute("DELETE FROM memos WHERE memo_number = ? AND fan_number = ?", (memo_number, fan_number)).rowcount == 1


def add_messages(fan_number: int, idol_number: int, question: str, asked_at: str, answer: str, image_url: str | None, answered_at: str) -> None:
    """팬의 말과 아이돌의 답(받은 사진의 주소 포함)을 차례로 저장합니다."""
    rows = [(fan_number, idol_number, "user", question, None, asked_at), (fan_number, idol_number, "assistant", answer, image_url, answered_at)]
    with connect() as connection:
        connection.executemany("INSERT INTO messages (fan_number, idol_number, role, content, image_url, created_at) VALUES (?, ?, ?, ?, ?, ?)", rows)


def add_photo(fan_number: int, idol_number: int, file_name: str, sent_on: str, limit: int) -> bool:
    """그날 보낸 사진이 limit 장보다 적을 때만 저장합니다. 한 번의 SQL 이라 동시에 불러도 넘지 않습니다."""
    sql = "INSERT INTO photos (fan_number, idol_number, file_name, sent_on) SELECT ?, ?, ?, ? WHERE (SELECT COUNT(*) FROM photos WHERE fan_number = ? AND sent_on = ?) < ?"
    with connect() as connection:
        return connection.execute(sql, (fan_number, idol_number, file_name, sent_on, fan_number, sent_on, limit)).rowcount == 1


def delete_photo(file_name: str) -> None:
    """만들지 못한 사진의 기록을 지웁니다."""
    with connect() as connection:
        connection.execute("DELETE FROM photos WHERE file_name = ?", (file_name,))


def find_messages(fan_number: int, idol_number: int, limit: int) -> list[dict[str, Any]]:
    """최근 대화를 limit 개까지 오래된 것부터 읽습니다. limit 이 -1 이면 모두 읽습니다."""
    rows = read_rows("SELECT role, content, image_url, created_at FROM messages WHERE fan_number = ? AND idol_number = ? ORDER BY message_number DESC LIMIT ?", (fan_number, idol_number, limit))
    return rows[::-1]
