"""쇼핑몰의 SQLite DB 에 연결합니다(제공 파일, 고치지 않습니다).

shop.db 에는 테이블 다섯 개가 들어 있습니다.
- products: 상품 60개. product_number, name, category, image_file
- posts: 후기 40건. post_number, product, rating, content
- users: 연습용 회원 5명. user_number, login_id, password_hash, name, role
- sessions: 로그인할 때 발급한 토큰. token, user_number, created_at
- api_keys: 회원마다 하나씩 발급한 API 키의 해시. user_number, key_hash, created_at
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "shop.db"


def open_connection() -> sqlite3.Connection:
    """DB 연결을 열어 돌려줍니다. 읽은 행은 딕셔너리로 나옵니다."""
    # FastAPI 는 def 함수를 여러 스레드에서 실행하므로, 연 스레드가 아니어도 연결을 쓰게 합니다
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = lambda cursor, row: {column[0]: value for column, value in zip(cursor.description, row)}
    return connection
