"""2단계: 요청 스키마, 응답 스키마와 422 입니다. 받은 주문을 DB 에 저장합니다.

실행: uv run uvicorn 02_schemas:app
자동 문서: 서버를 켠 뒤 브라우저로 http://127.0.0.1:8000/docs 를 엽니다
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from utils.bookstore_db import open_connection

app = FastAPI(title="온라인 서점")


# ---------- 설명: 스키마와 요청 스키마 ----------
# 스키마: 주고받는 JSON 에 어떤 값을 어떤 종류로 담을지 정한 규칙입니다
# Pydantic: 값이 규칙에 맞는지 검사하는 패키지입니다. BaseModel 을 상속한 클래스가 스키마가 됩니다
# 요청 본문: 주소와 따로 요청에 담아 보내는 데이터입니다. 여기서는 JSON 을 보냅니다
# 요청 스키마: 클라이언트가 본문에 담아 보낼 값을 정합니다. POST, PUT, PATCH 에 씁니다. GET 은 보통 본문이 없어 1단계처럼 주소로 값을 받습니다
# 422: 요청 값이 정한 형식에 맞지 않을 때의 상태 코드입니다. 엔드포인트 함수는 실행되지 않습니다

# ---------- 예시 1: 주문 요청 스키마 ----------
# 맞는 예: {"book_number": 12, "quantity": 1}
# 틀린 예: {"book_number": 12, "quantity": 0}  → quantity 가 1 보다 작아 422
class OrderRequest(BaseModel):
    """POST /orders 의 요청 본문입니다."""

    book_number: int
    quantity: int = Field(ge=1, le=10)  # Field: 값의 범위를 정합니다. 1 이상 10 이하
    memo: str = ""  # 배송 메모. 기본값이 있어 보내지 않아도 됩니다


# ---------- 설명: 응답 스키마 ----------
# 응답 스키마: 클라이언트에게 돌려줄 값을 정합니다. GET 을 포함해 JSON 으로 답하는 모든 요청에 쓸 수 있습니다
# 장점 1: 스키마에 없는 값은 응답에서 빠집니다. 원가나 비밀번호가 실수로 나가지 않습니다
# 장점 2: 스키마에 맞출 수 없는 값이면 500 으로 답합니다. 잘못된 데이터를 성공(200)으로 보내지 않습니다
# 장점 3: /docs 에 응답 형식이 나옵니다. 화면을 만드는 사람이 코드를 보지 않고도 받을 값을 압니다

# ---------- 예시 2: 주문 응답 스키마 ----------
# 값의 예: {"order_number": 504, "total_price": 24000}
class OrderResponse(BaseModel):
    """POST /orders 의 응답 본문입니다."""

    order_number: int
    total_price: int


# ---------- 예시 3: 두 스키마를 쓰는 주문 엔드포인트 ----------
# 요청 예: POST /orders, 본문 {"book_number": 12, "quantity": 1}
# 응답 예: {"order_number": 504, "total_price": 24000}
@app.post("/orders")
def create_order(order: OrderRequest) -> OrderResponse:  # 요청 본문을 검사해 order 에 넣습니다
    """주문을 저장하고 주문 번호와 금액을 돌려줍니다."""
    print("create_order 를 실행합니다")
    connection = open_connection()
    book = connection.execute("SELECT * FROM books WHERE book_number = ?", (order.book_number,)).fetchone()
    if book is None:
        connection.close()
        raise HTTPException(status_code=404, detail=f"{order.book_number}번 책을 찾을 수 없습니다.")

    # cost 는 서점이 책을 사 온 값이라 손님에게 보이면 안 됩니다
    saved = connection.execute(
        "INSERT INTO orders (book_number, quantity, total_price, total_cost, memo) VALUES (?, ?, ?, ?, ?) RETURNING *",
        (order.book_number, order.quantity, book["price"] * order.quantity, book["cost"] * order.quantity, order.memo),
    ).fetchone()  # RETURNING * 는 방금 저장한 행을 돌려줍니다. order_number 는 DB 가 정합니다
    connection.commit()  # 여기까지 해야 DB 파일에 저장됩니다
    connection.close()
    return OrderResponse.model_validate(saved)  # 저장한 행에서 응답 스키마에 있는 값만 담습니다(total_cost 는 빠짐)


# ---------- 직접 하기 ----------
class ReviewRequest(BaseModel):
    """POST /reviews 의 요청 본문입니다."""

    # TODO 5: 책 번호 book_number, 1 이상 5 이하인 별점 rating, 한 글자 이상인 후기 comment 를 적습니다
    book_number: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=10) # 후기 글은 최소 10자 이상


class ReviewResponse(BaseModel):
    """POST /reviews 의 응답 본문입니다."""

    review_number: int
    rating: int


# 요청 예: POST /reviews, 본문 {"book_number": 12, "rating": 5, "comment": "설명이 쉽습니다"}
# TODO 6: POST /reviews 요청을 받는 데코레이터를 적습니다
@app.post("/reviews")
def create_review(review: ReviewRequest) -> ReviewResponse:
    """후기를 저장하고 후기 번호와 별점을 돌려줍니다."""
    # TODO 6: 받은 후기를 reviews 테이블에 저장하고 ReviewResponse 로 답합니다. 책 번호가 있는지는 확인하지 않아도 됩니다
    # SQL: INSERT INTO reviews (book_number, rating, comment) VALUES (?, ?, ?) RETURNING *
    connection = open_connection()
    book = connection.execute("SELECT * FROM books WHERE book_number = ?", (review.book_number,)).fetchone()

    # 잘못된 책에 대해서 리뷰를 달 경우 404 에러 발생
    if book is None:
        connection.close()
        raise HTTPException(status_code=404, detail=f"{review.book_number}번 책을 찾을 수 없습니다.")

    # 댓글을 DB에 저장
    saved = connection.execute(
        "INSERT INTO reviews (book_number, rating, comment) VALUES (?, ?, ?) RETURNING *",
        (review.book_number, review.rating, review.comment),
    ).fetchone()  # RETURNING * 는 방금 저장한 행을 돌려줍니다. order_number 는 DB 가 정합니다
    connection.commit()  # 여기까지 해야 DB 파일에 저장됩니다
    connection.close()
    return ReviewResponse.model_validate(saved)  # 저장한 행에서 응답 스키마에 있는 값만 담습니다(total_cost 는 빠짐)
