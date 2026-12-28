"""SQLite 테이블과 JSON 초기 데이터를 준비합니다."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from app.core.config import IDOLS_JSON_PATH, SCHEDULES_JSON_PATH
from app.db.connection import open_connection


def _read_json(path: Path) -> list[dict[str, Any]]:
    """JSON 파일이 목록인지 확인하고 읽습니다."""
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError(f"JSON 최상위 값은 목록이어야 합니다: {path}")
    return data


def _normalize_datetime(value: str) -> str:
    """ISO 8601 일정 시각을 초 단위 문자열로 맞춥니다."""
    return datetime.fromisoformat(value).isoformat(timespec="seconds")


def initialize_database() -> None:
    """테이블을 만들고 아이돌 테이블이 비었을 때 JSON을 한 번 적재합니다."""
    connection = open_connection()
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS idols (
                idol_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                image TEXT NOT NULL,
                age INTEGER NOT NULL,
                personality TEXT NOT NULL,
                speaking_style TEXT NOT NULL,
                world TEXT NOT NULL,
                look TEXT NOT NULL,
                likes TEXT NOT NULL,
                catchphrase TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS schedules (
                schedule_id INTEGER PRIMARY KEY,
                idol_id INTEGER NOT NULL REFERENCES idols(idol_id),
                title TEXT NOT NULL,
                kind TEXT NOT NULL,
                starts_at TEXT NOT NULL,
                UNIQUE (idol_id, starts_at)
            );

            CREATE INDEX IF NOT EXISTS idx_schedules_starts_at
                ON schedules(starts_at);

            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                nickname TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('fan', 'manager'))
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                expires_at INTEGER NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_sessions_user_id
                ON sessions(user_id);

            CREATE TABLE IF NOT EXISTS memories (
                memory_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                idol_id INTEGER NOT NULL REFERENCES idols(idol_id),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_memories_owner
                ON memories(user_id, idol_id, memory_id);

            CREATE TABLE IF NOT EXISTS conversations (
                message_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                idol_id INTEGER NOT NULL REFERENCES idols(idol_id),
                user_message TEXT NOT NULL,
                idol_reply TEXT NOT NULL,
                photo_url TEXT,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_conversations_owner
                ON conversations(user_id, idol_id, message_id);

            CREATE TABLE IF NOT EXISTS photo_usage (
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                usage_date TEXT NOT NULL,
                count INTEGER NOT NULL CHECK (count >= 0),
                PRIMARY KEY (user_id, usage_date)
            );
            """
        )

        idol_count = connection.execute("SELECT COUNT(*) FROM idols").fetchone()[0]
        if idol_count == 0:
            idols = _read_json(IDOLS_JSON_PATH)
            schedules = _read_json(SCHEDULES_JSON_PATH)
            with connection:
                connection.executemany(
                    """
                    INSERT INTO idols (
                        idol_id, name, image, age, personality, speaking_style,
                        world, look, likes, catchphrase
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            idol["idol_number"],
                            idol["name"],
                            idol["image"],
                            idol["age"],
                            idol["personality"],
                            idol["speaking_style"],
                            idol["world"],
                            idol["look"],
                            json.dumps(idol["likes"], ensure_ascii=False),
                            idol["catchphrase"],
                        )
                        for idol in idols
                    ],
                )
                connection.executemany(
                    """
                    INSERT INTO schedules (
                        schedule_id, idol_id, title, kind, starts_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            schedule["schedule_number"],
                            schedule["idol_number"],
                            schedule["title"],
                            schedule["kind"],
                            _normalize_datetime(schedule["starts_at"]),
                        )
                        for schedule in schedules
                    ],
                )
    finally:
        connection.close()
