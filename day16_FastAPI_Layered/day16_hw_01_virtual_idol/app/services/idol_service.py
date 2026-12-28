"""아이돌 조회 흐름을 담당합니다."""

import json
import sqlite3
from typing import Any

from app.db import idol_store


def _image_url(image: str) -> str:
    return f"/profiles/{image}"


def read_idols(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    """목록 응답에 필요한 프로필 사진 주소를 붙입니다."""
    return [
        {
            "idol_id": row["idol_id"],
            "name": row["name"],
            "age": row["age"],
            "image_url": _image_url(row["image"]),
        }
        for row in idol_store.find_idols(connection)
    ]


def find_idol(connection: sqlite3.Connection, idol_id: int) -> dict[str, Any] | None:
    """상세 프로필과 사진 주소를 조회합니다."""
    row = idol_store.find_idol(connection, idol_id)
    if row is None:
        return None
    return {
        "idol_id": row["idol_id"],
        "name": row["name"],
        "age": row["age"],
        "personality": row["personality"],
        "speaking_style": row["speaking_style"],
        "world": row["world"],
        "look": row["look"],
        "likes": json.loads(row["likes"]),
        "catchphrase": row["catchphrase"],
        "image_url": _image_url(row["image"]),
    }
