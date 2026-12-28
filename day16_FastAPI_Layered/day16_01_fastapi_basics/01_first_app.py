"""1단계: FastAPI 앱과 GET 엔드포인트입니다. 주소로 값을 받아 SQLite DB 에서 찾고 JSON 으로 답합니다.

실행: uv run uvicorn 01_first_app:app
자동 문서: 서버를 켠 뒤 브라우저로 http://127.0.0.1:8000/docs 를 엽니다
"""

from fastapi import FastAPI, HTTPException

from utils.bookstore_db import open_connection

# FastAPI: 파이썬 함수로 API 서버를 만드는 프레임워크입니다. app 이 요청을 받아 맞는 함수로 보냅니다
app = FastAPI(title="온라인 서점")  # title 은 /docs 화면의 제목입니다


# ---------- 설명: 엔드포인트와 HTTP 메서드 ----------
# 엔드포인트: 요청을 보내는 API 주소입니다. 예: /categories
# HTTP 메서드: 요청이 무엇을 하려는지 나타냅니다. 주소가 같아도 메서드가 다르면 다른 함수가 실행됩니다
#   GET     읽기              예: 책 목록 보기
#   POST    새로 만들기, 처리  예: 주문하기, 챗봇에 질문하기
#   PUT     전체 바꾸기        예: 배송지 전체를 새 값으로 바꾸기
#   PATCH   일부 고치기        예: 상품 이름만 고치기
#   DELETE  지우기            예: 후기 지우기
# 데코레이터: 메서드와 엔드포인트를 바로 아래 함수에 연결하는 표시입니다. @app.get, @app.post 처럼 메서드 이름을 씁니다

# ---------- 예시 1: 서점 인사말 ----------
# 요청 예: GET /  → read_root 를 실행합니다
# 응답 예: {"message": "온라인 서점 API 입니다"}
@app.get("/")
def read_root():
    """서점 인사말을 돌려줍니다."""
    return {"message": "숙대 온라인 서점 API 입니다"}  # 딕셔너리는 JSON 응답 본문이 됩니다


# ---------- 예시 2: DB 에서 읽은 분야 목록 ----------
# 요청 예: GET /categories
# 응답 예: [{"category": "경영"}, {"category": "데이터"}, ...]
@app.get("/categories")
def read_categories():
    """책의 분야 목록을 돌려줍니다."""
    connection = open_connection()  # DB 연결을 엽니다
    categories = connection.execute("SELECT DISTINCT category FROM books ORDER BY category").fetchall()
    connection.close()  # 다 읽었으면 연결을 닫습니다
    return categories


# ---------- 설명: 경로 매개변수와 상태 코드 ----------
# 경로 매개변수: 주소 안에 넣어 보내는 값입니다. {book_number} 자리의 값이 같은 이름의 인자로 들어옵니다
# 상태 코드: 결과를 알리는 세 자리 숫자입니다. 200 은 성공, 404 는 찾는 것이 없음입니다
# HTTPException: 함수를 멈추고, 정한 상태 코드와 안내 문장으로 답합니다

# ---------- 예시 3: 번호로 책 한 권 찾기 ----------
# 요청 예: GET /books/12  → book_number 에 12 가 들어옵니다
# 응답 예: {"book_number": 12, "title": "쉽게 배우는 AI", "category": "프로그래밍", "price": 24000}
@app.get("/books/{book_number}")
def read_book(book_number: int):  # FastAPI 가 정수로 바꿔 넣습니다. 바꿀 수 없으면 422 로 답합니다
    """번호로 책 한 권을 돌려줍니다."""
    connection = open_connection()
    book = connection.execute(
        "SELECT book_number, title, category, price FROM books WHERE book_number = ?",
        (book_number,),  # SQL 의 ? 자리에 들어갈 값을 튜플로 넘깁니다. 값이 하나여도 쉼표를 붙입니다
    ).fetchone()
    connection.close()

    if book is None:  # 그 번호의 책이 없으면 fetchone 은 None 을 돌려줍니다
        raise HTTPException(status_code=404, detail=f"{book_number}번 책을 찾을 수 없습니다.")
    return book


# ---------- 설명: 쿼리 스트링 ----------
# 쿼리 스트링: 주소의 ? 뒤에 이름=값 으로 붙이는 값입니다. 여러 개면 & 로 잇습니다
# 주소의 중괄호에 없는 인자는 쿼리 스트링에서 받습니다

# ---------- 예시 4: 제목과 가격으로 책 검색 ----------
# 요청 예: GET /books?keyword=엑셀&max_price=20000  → keyword 에 엑셀, max_price 에 20000 이 들어옵니다
# 응답 예: [{"book_number": 19, "title": "엑셀 첫걸음", "category": "데이터", "price": 16000}, ...]
@app.get("/books")
def search_books(keyword: str = "", max_price: int = 100000):  # 기본값이 있으면 보내지 않아도 됩니다
    """제목에 keyword 가 있고 가격이 max_price 이하인 책을 돌려줍니다."""
    connection = open_connection()
    books = connection.execute(
        "SELECT book_number, title, category, price FROM books WHERE title LIKE ? AND price <= ? ORDER BY book_number",
        (f"%{keyword}%", max_price),  # LIKE 의 % 자리에는 어떤 글자가 와도 되고, 없어도 됩니다
    ).fetchall()
    connection.close()
    return books


# ---------- 예시 5: 경로 매개변수와 쿼리 스트링 함께 쓰기 ----------
# 요청 예: GET /books/12/reviews?min_rating=4  → book_number 에 12, min_rating 에 4 가 들어옵니다
# 응답 예: [{"rating": 5, "comment": "설명이 쉽습니다"}]
@app.get("/books/{book_number}/reviews")
def read_reviews(book_number: int, min_rating: int = 1):
    """한 책의 후기 가운데 별점이 min_rating 이상인 것을 돌려줍니다."""
    connection = open_connection()
    reviews = connection.execute(
        "SELECT rating, comment FROM reviews WHERE book_number = ? AND rating >= ? ORDER BY review_number",
        (book_number, min_rating),
    ).fetchall()
    connection.close()
    return reviews


# ---------- 직접 하기 ----------
# 함수마다 위에 데코레이터를 적고, pass 를 지우고 본문을 채웁니다
# TODO 1: GET /notices 요청을 받는 데코레이터를 적습니다
@app.get("/notices")
def read_notices():
    """공지 목록을 돌려줍니다."""
    # TODO 1: notices 테이블에서 공지를 모두 읽어 돌려줍니다
    # SQL: SELECT title, content FROM notices ORDER BY notice_number
    connection = open_connection()
    notices = connection.execute("SELECT title, content FROM notices ORDER BY notice_number").fetchall()
    connection.close()
    return notices


# TODO 2: GET /orders/501 처럼 주문 번호가 든 요청을 받는 데코레이터를 적습니다
@app.get("/orders/{order_number}")
def read_order(order_number: int):
    """번호로 주문 한 건을 돌려줍니다."""
    # TODO 2: orders 테이블에서 번호가 같은 주문 한 건을 읽어 돌려줍니다
    connection = open_connection()
    # SQL: SELECT order_number, customer_number, book_number, status FROM orders WHERE order_number = ?
    order = connection.execute("SELECT order_number, customer_number, book_number, status FROM orders WHERE order_number = ?", (order_number,)).fetchone()
    connection.close()
    # TODO 3: 없는 번호면 404 와 안내 문장으로 답합니다
    if order is None:
        raise HTTPException(status_code=404, detail=f"{order_number}번 주문을 찾을 수 없습니다.")
    return order


# TODO 4: GET /orders 요청을 받는 데코레이터를 적습니다
@app.get("/orders")
def search_orders(status: str = "배송 중"):
    """배송 상태가 같은 주문을 돌려줍니다."""
    # TODO 4: 쿼리 스트링으로 받을 인자 status 를 더합니다. 기본값은 "배송 중" 입니다
    # orders 테이블에서 배송 상태가 같은 주문을 모두 읽어 돌려줍니다
    # SQL: SELECT order_number, customer_number, book_number, status FROM orders WHERE status = ? ORDER BY order_number
    connection = open_connection()
    orders = connection.execute("SELECT order_number, customer_number, book_number, status FROM orders WHERE status = ? ORDER BY order_number", (status,)).fetchall()
    connection.close()
    return orders
