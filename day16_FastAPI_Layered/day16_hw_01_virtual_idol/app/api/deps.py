"""요청에서 함께 쓰는 의존성입니다."""

import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends

from app.db.connection import open_connection


def get_connection() -> Iterator[sqlite3.Connection]:
    """요청마다 DB 연결을 열고 응답이 끝난 뒤 닫습니다."""
    connection = open_connection()
    try:
        yield connection
    finally:
        connection.close()


ConnectionDep = Annotated[sqlite3.Connection, Depends(get_connection)]
