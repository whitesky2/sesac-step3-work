"""온라인 서점의 SQLite 샘플 DB 입니다(제공 파일, 고치지 않습니다).

서버를 켤 때 실습 폴더에 bookstore.db 를 만들고 책 60권, 주문 세 건, 후기 세 건, 공지 두 건, 고객 두 명을 넣습니다.
처음 상태로 되돌리려면 서버를 끄고 bookstore.db 를 지웁니다.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "bookstore.db"
SETUP_SQL = """
CREATE TABLE IF NOT EXISTS books (book_number INTEGER PRIMARY KEY, title TEXT, category TEXT, price INTEGER, cost INTEGER, stock INTEGER);
CREATE TABLE IF NOT EXISTS orders (
    order_number INTEGER PRIMARY KEY, customer_number INTEGER DEFAULT 1, book_number INTEGER, quantity INTEGER,
    total_price INTEGER, total_cost INTEGER, memo TEXT DEFAULT '', status TEXT DEFAULT '배송 중'
);
CREATE TABLE IF NOT EXISTS reviews (review_number INTEGER PRIMARY KEY, book_number INTEGER, rating INTEGER, comment TEXT);
CREATE TABLE IF NOT EXISTS notices (notice_number INTEGER PRIMARY KEY, title TEXT, content TEXT);
CREATE TABLE IF NOT EXISTS customers (customer_number INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, api_key TEXT UNIQUE, chat_limit INTEGER DEFAULT 3);
CREATE TABLE IF NOT EXISTS chats (
    chat_number INTEGER PRIMARY KEY, customer_number INTEGER, question TEXT, answer TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""
FIRST_ORDERS = [
    (501, 1, 12, 1, 24000, 16000, "", "배송 중"),
    (502, 1, 10, 1, 18000, 12000, "", "배송 완료"),
    (503, 2, 11, 1, 21000, 14000, "", "배송 중"),
]
FIRST_REVIEWS = [
    (1, 12, 5, "설명이 쉽습니다"),
    (2, 12, 3, "예제가 더 많으면 좋겠습니다"),
    (3, 10, 4, "처음 배우기에 좋습니다"),
]
FIRST_NOTICES = [
    (1, "연말 배송 안내", "12월 31일 주문은 1월 4일에 보냅니다"),
    (2, "새 책 입고", "쉽게 배우는 AI 가 들어왔습니다"),
]
FIRST_CUSTOMERS = [  # 연습용 키입니다. chat_limit 은 1분에 보낼 수 있는 질문 수입니다
    (1, "홍길동", "hong@example.com", "hong-key", 3),
    (2, "김철수", "kim@example.com", "kim-key", 30),
]
FIRST_BOOKS = [
    (10, "처음 만나는 파이썬", "프로그래밍", 18000, 12000, 3),
    (11, "데이터로 읽는 세상", "데이터", 21000, 14000, 2),
    (12, "쉽게 배우는 AI", "프로그래밍", 24000, 16000, 5),
    (13, "그림으로 보는 통계", "데이터", 19000, 13000, 4),
]
TITLES = ["{} 첫걸음", "그림으로 배우는 {}", "하루 한 장 {}", "실무에서 쓰는 {}"]
TOPICS = [
    ("자바", "프로그래밍"), ("자바스크립트", "프로그래밍"), ("리눅스", "프로그래밍"), ("깃", "프로그래밍"), ("도커", "프로그래밍"),
    ("엑셀", "데이터"), ("SQL", "데이터"), ("시각화", "데이터"), ("머신러닝", "데이터"),
    ("마케팅", "경영"), ("회계", "경영"), ("기획", "경영"),
    ("타이포그래피", "디자인"), ("색채", "디자인"),
]


def sample_books() -> list[tuple]:
    """책 60권의 (번호, 제목, 분야, 가격, 사 온 값, 재고) 를 만듭니다."""
    books = list(FIRST_BOOKS)
    for title in TITLES:
        for topic, category in TOPICS:
            number = 10 + len(books)
            price = 15000 + number * 7 % 12 * 1000
            books.append((number, title.format(topic), category, price, price - 6000, number % 5 + 1))
    return books


def open_connection() -> sqlite3.Connection:
    """DB 연결을 열어 돌려줍니다. 읽은 행은 딕셔너리로 나옵니다."""
    # FastAPI 는 def 함수를 여러 스레드에서 실행하므로, 연 스레드가 아니어도 연결을 쓰게 합니다
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = lambda cursor, row: {column[0]: value for column, value in zip(cursor.description, row)}
    return connection


def prepare_database() -> None:
    """테이블을 만들고 샘플 데이터를 넣습니다. 이미 있는 행은 그대로 둡니다."""
    connection = open_connection()
    connection.executescript(SETUP_SQL)
    connection.executemany("INSERT OR IGNORE INTO books VALUES (?, ?, ?, ?, ?, ?)", sample_books())
    connection.executemany("INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", FIRST_ORDERS)
    connection.executemany("INSERT OR IGNORE INTO reviews VALUES (?, ?, ?, ?)", FIRST_REVIEWS)
    connection.executemany("INSERT OR IGNORE INTO notices VALUES (?, ?, ?)", FIRST_NOTICES)
    connection.executemany("INSERT OR IGNORE INTO customers VALUES (?, ?, ?, ?, ?)", FIRST_CUSTOMERS)
    connection.commit()
    connection.close()


prepare_database()  # 서버가 켜지며 이 파일을 불러올 때 한 번 실행합니다
