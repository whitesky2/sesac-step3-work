"""3단계: 의존성(Depends)과 lifespan 입니다. Solar 로 답하는 책 상담 API 를 만듭니다.

앱이 켜질 때 한 번: 챗봇 준비
요청마다: DB 연결, 고객 확인, 질문 횟수 확인, 질문 검사, 책 목록 읽기

실행: uv run uvicorn 03_dependencies:app
자동 문서: 서버를 켠 뒤 브라우저로 http://127.0.0.1:8000/docs 를 엽니다
"""

import re
import secrets
import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from utils.bookstore_db import open_connection
from utils.chatbot import BookChatbot  # 책을 추천하는 챗봇. Solar 가 답합니다

app = FastAPI(title="온라인 서점")


# ---------- 설명: 의존성과 Depends ----------
# 의존성(dependency): 함수가 일할 때 필요한 것입니다. 예: DB 연결, 챗봇, 확인을 마친 고객
# 의존성 함수: 그 필요한 것을 준비하는 함수입니다. FastAPI 가 먼저 실행해 결과를 엔드포인트 함수에 넣어 줍니다
# 의존성의 필요성 : 
# (1) 엔드포인트(API)가 실행되는데 필요한 것을 미리 준비해서 전달
# - DB 연결, 챗본 준비
# (2) 엔드포인트(API)가 로직이 실행되기 전에 요청을 검사하고, 조건에 맞지 않으면 걸러내는 역할로도 활용
# - 로그인이 되어있는지, 요청이 단위 시간동안 너무 많이 했는지 여부 (많이 했다면 차단)

# Depends(함수): 인자에 넣을 값을 준비할 의존성 함수를 지정합니다. Depends(get_connection) 이면 get_connection 이 넘겨준 값이 인자에 들어갑니다
# Annotated[형식, Depends(함수)]: 값의 형식(타입)과 준비할 함수를 묶습니다. 이름을 붙여 여러 함수에서 다시 씁니다
# 형식에는 함수가 return 이나 yield 로 넘겨주는 값의 타입을 적습니다

# ---------- 예시 1: DB 연결은 요청마다 ----------
def get_connection() -> Iterator[sqlite3.Connection]:
    """요청마다 DB 연결을 열어 넘겨주고, 요청이 끝나면 닫습니다. SQLite 는 파일을 여는 것이라 보통 1ms 도 걸리지 않습니다."""

    # 준비 단계 : 요청마다 DB를 연결한다.
    print("DB 연결을 엽니다")
    connection = open_connection()

    try:
        # 실행 단계 : 열린 연결을 엔드포인트 함수의 인자로 전달
        yield connection  # 이 값이 엔드포인트 함수의 인자로 들어갑니다
    finally:  # 404 로 끝난 요청에서도 닫습니다
        # 정리 단계 : API 요청 처리가 끝나면 연결을 닫는다.
        connection.close()
        print("DB 연결을 닫습니다")


# ConnectionDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 get_connection 을 실행해 DB 연결을 넣어 줍니다
ConnectionDep = Annotated[sqlite3.Connection, Depends(get_connection)]


# 요청 예: GET /books/12
# 1단계의 read_book 과 같은 일을 합니다. 의존성이 연결을 열고 닫으므로 그 코드가 없습니다
@app.get("/books/{book_number}")
def read_book(book_number: int, connection: ConnectionDep):  # FastAPI 가 get_connection() 을 호출해 yield 한 연결을 connection 에 넣어 줍니다
    """번호로 책 한 권을 돌려줍니다."""
    book = connection.execute(
        "SELECT book_number, title, category, price FROM books WHERE book_number = ?",
        (book_number,),
    ).fetchone()
    if book is None:
        raise HTTPException(status_code=404, detail=f"{book_number}번 책을 찾을 수 없습니다.")
    return book


# ---------- 설명: lifespan 과 scope ----------
# lifespan: 앱이 켜질 때부터 꺼질 때까지의 구간입니다. 모든 요청이 함께 쓸 것을 켜질 때 한 번 준비합니다
# scope: 준비한 것을 언제 정리할지 정합니다
#   "function":        엔드포인트 함수 실행 → 정리 → 응답 보내기. 정리하다 오류가 나면 응답이 500 이 됩니다
#   "request"(기본값): 엔드포인트 함수 실행 → 응답 보내기 → 정리. 응답을 보내는 동안에도 쓸 수 있습니다. 예: get_connection
#   "lifespan":        앱 켜짐 → 준비 → 모든 요청이 함께 씀 → 앱 꺼짐 → 정리. 예: get_chatbot

# ---------- 예시 2: 챗봇은 앱이 켜질 때 한 번 ----------
def get_chatbot() -> Iterator[BookChatbot]:
    """앱이 켜질 때 챗봇을 한 번 준비하고, 꺼질 때 정리합니다."""
    # 준비 단계(startup): 앱이 켜질 때 한 번 실행합니다
    chatbot = BookChatbot()  # 키가 없으면 여기서 멈춰, 질문을 받기 전에 알 수 있습니다

    # 실행 단계: 앱이 켜져 있는 동안 모든 요청이 이 챗봇을 함께 씁니다
    yield chatbot

    # 정리 단계(shutdown): 앱이 꺼질 때 한 번 실행합니다
    chatbot.close()  # Solar 와 맺은 연결을 닫습니다
    print("[꺼질 때] 챗봇을 정리합니다")


ChatbotDep = Annotated[BookChatbot, Depends(get_chatbot, scope="lifespan")]


# ---------- 설명: 입력 가드레일 ----------
# 입력 가드레일: 받지 않을 입력을 모델에 보내기 전에 걸러 내는 검사입니다. 모델 비용과 개인정보 유출을 줄입니다
# 요청 스키마는 글자 수처럼 값의 조건을 검사합니다. 주민등록번호처럼 글 속에서 찾아야 하는 내용은 의존성 함수로 검사합니다
# 400: 형식은 맞지만 서버가 받지 않기로 한 요청일 때 쓰는 상태 코드입니다

# ---------- 예시 3: 질문 검사(간단한 입력 가드레일) ----------
RESIDENT_NUMBER = re.compile(r"\d{6}[- ]?[1-8]\d{6}")  # 생년월일 6자리와 뒤 7자리. 가운데 - 는 없어도 찾습니다


class ChatRequest(BaseModel):
    """챗봇에 보내는 요청 본문입니다. 빈 질문과 너무 긴 질문에는 422 로 답합니다."""

    model_config = ConfigDict(str_strip_whitespace=True)  # 앞뒤 공백을 지운 뒤 검사합니다. 공백만 있는 "   " 도 빈 질문이 됩니다
    question: str = Field(min_length=1, max_length=200)  # 1자 이상 200자 이하


class ChatResponse(BaseModel):
    """챗봇의 응답 본문입니다."""

    answer: str


def check_question(request: ChatRequest) -> ChatRequest:
    """입력 가드레일입니다. 주민등록번호가 든 질문이면 400 으로 답하고, 아니면 요청을 그대로 돌려줍니다."""
    print("질문을 검사합니다")
    if RESIDENT_NUMBER.search(request.question):
        raise HTTPException(status_code=400, detail="주민등록번호는 보낼 수 없습니다. 지우고 다시 보내 주십시오.")
    return request


CheckedRequestDep = Annotated[ChatRequest, Depends(check_question)]  # 스키마와 check_question 을 모두 통과한 요청


# ---------- 설명: 다른 의존성을 받는 의존성 함수 ----------
# 의존성 함수도 다른 의존성을 인자로 받습니다

# ---------- 예시 4: 앞의 셋을 함께 쓰는 비회원 상담 ----------
def get_books(connection: ConnectionDep) -> list[dict]:  # ConnectionDep 으로 DB 연결을 받습니다
    """챗봇에 줄 책 목록을 요청마다 읽습니다. 가격을 고치면 다음 요청부터 새 가격으로 답합니다."""
    return connection.execute("SELECT title, category, price FROM books ORDER BY book_number").fetchall()


BooksDep = Annotated[list[dict], Depends(get_books)]


# 요청 예: POST /guest/chat, 본문 {"question": "엑셀을 배우고 싶어요"}
# 응답 예: {"answer": "엑셀 첫걸음(16000원)과 ..."}  답의 글은 모델이 만들어 보낼 때마다 조금 다를 수 있습니다
# 막히는 예: "" 와 "   " 는 422, "주민등록번호 900101-1234567 로 가입해 주세요" 는 400. 셋 다 Solar 를 부르지 않습니다
@app.post("/guest/chat")
def guest_chat(request: CheckedRequestDep, chatbot: ChatbotDep, books: BooksDep) -> ChatResponse:
    """검사를 통과한 질문에 답합니다. 누구나 보낼 수 있습니다."""
    return ChatResponse(answer=chatbot.answer(request.question, books))


# ---------- 설명: API 키와 409 ----------
# API 키: 요청을 보낸 고객을 확인하는 긴 문자열입니다. 서버가 만들어 등록할 때 한 번만 보여 줍니다
# 409: 이미 있는 것과 겹쳐서 처리할 수 없을 때의 상태 코드입니다

# ---------- 예시 5: 고객 등록과 키 발급 ----------
class CustomerCreate(BaseModel):
    """고객 등록의 요청 본문입니다."""

    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=20)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+$")  # 글자@글자 모양만 받습니다


class IssuedKey(BaseModel):
    """발급한 키를 담는 응답 본문입니다."""

    api_key: str


def make_api_key() -> str:
    """남이 짐작할 수 없는 키를 만듭니다. secrets 는 비밀번호와 키를 만들 때 쓰는 파이썬 기본 모듈입니다."""
    return secrets.token_urlsafe(24)  # 주소와 헤더에 쓸 수 있는 무작위 글자 32자


# 요청 예: POST /customers, 본문 {"name": "이영희", "email": "lee@example.com"}
# 응답 예: {"api_key": "무작위 글자 32자"}  같은 이메일로 한 번 더 보내면 409
@app.post("/customers")
def create_customer(request: CustomerCreate, connection: ConnectionDep) -> IssuedKey:
    """고객을 등록하고 키를 발급합니다."""
    api_key = make_api_key()
    # customers 의 email 은 UNIQUE(같은 값을 두 번 저장할 수 없음)입니다. OR IGNORE 는 겹치면 저장하지 않고 넘어갑니다
    saved = connection.execute(
        "INSERT OR IGNORE INTO customers (name, email, api_key) VALUES (?, ?, ?)",
        (request.name, request.email, api_key),
    )
    connection.commit()
    if saved.rowcount == 0:  # 저장한 행이 없으면 이미 있는 이메일입니다
        raise HTTPException(status_code=409, detail="이미 등록한 이메일입니다.")
    return IssuedKey(api_key=api_key)


# ---------- 설명: 요청 헤더와 401 ----------
# 요청 헤더: 본문과 따로 보내는 요청의 부가 정보입니다. 키는 보통 여기에 담습니다
# Header(): 값을 요청 헤더에서 받습니다. 인자 x_api_key 에 헤더 X-API-Key 의 값이 들어옵니다
# 401: 누가 보냈는지 확인할 수 없을 때의 상태 코드입니다. 여기서 401 로 답하면 엔드포인트 함수는 실행되지 않습니다

# ---------- 예시 6: 고객 확인 ----------
def get_customer(connection: ConnectionDep, x_api_key: Annotated[str | None, Header()] = None) -> dict:
    """키로 고객을 찾습니다. 키가 없거나 틀리면 401 로 답합니다."""
    print("고객을 확인합니다")
    customer = connection.execute("SELECT * FROM customers WHERE api_key = ?", (x_api_key,)).fetchone()
    if customer is None:
        raise HTTPException(status_code=401, detail="X-API-Key 헤더의 키가 없거나 틀립니다.")
    return customer


CustomerDep = Annotated[dict, Depends(get_customer)]


# 요청 예: GET /me, 헤더 X-API-Key: hong-key
# 응답 예: {"name": "홍길동", "chat_limit": 3}
# 틀린 키 예: 헤더 X-API-Key: wrong-key  → 401
@app.get("/me")
def read_me(customer: CustomerDep):
    """키의 주인인 고객의 이름과 1분에 보낼 수 있는 질문 수를 돌려줍니다."""
    return {"name": customer["name"], "chat_limit": customer["chat_limit"]}


# ---------- 직접 하기: 키 재발급 ----------
# 요청 예: POST /me/key, 헤더 X-API-Key: 지금 쓰는 키
# TODO 7: POST /me/key 요청을 받는 데코레이터를 적습니다
@app.post("/me/key")
def reissue_key(customer: CustomerDep, connection: ConnectionDep) -> IssuedKey:
    """키가 남에게 알려졌을 때 새 키를 발급합니다. 쓰던 키로는 더 이상 요청할 수 없습니다."""
    # TODO 7: 새 키를 만들어 customers 테이블에서 이 고객의 키를 바꾸고 commit 한 뒤 IssuedKey 로 답합니다
    # SQL: UPDATE customers SET api_key = ? WHERE customer_number = ?
    api_key = make_api_key()
    connection.execute("UPDATE customers SET api_key = ? WHERE customer_number = ?", (api_key, customer["customer_number"]))
    connection.commit()
    return IssuedKey(api_key=api_key)


# ---------- 설명: 429 ----------
# 429: 정해진 시간에 요청을 너무 많이 보냈을 때의 상태 코드입니다

# ---------- 직접 하기: 고객만 쓰는 상담 ----------
def check_chat_limit(customer: CustomerDep, connection: ConnectionDep) -> dict:
    """최근 1분 동안 보낸 질문이 한도보다 적으면 고객을 돌려줍니다. 한도를 채웠으면 429 로 답합니다."""
    print("질문 횟수를 확인합니다")
    row = connection.execute(
        "SELECT COUNT(*) AS count FROM chats WHERE customer_number = ? AND created_at > datetime('now', '-1 minute')",
        (customer["customer_number"],),
    ).fetchone()
    # TODO 8: row["count"] 가 customer["chat_limit"] 이상이면 429 와 안내 문장으로 답하고, 아니면 customer 를 돌려줍니다
    if row['count'] >= customer['chat_limit']:
        raise HTTPException(status_code=429, detail=f"질문은 1분에 {customer['chat_limit']}번까지 보낼 수 있습니다. 잠시 뒤 다시 보내주세요.")

    return customer

AllowedCustomerDep = Annotated[dict, Depends(check_chat_limit)]  # 고객 확인과 질문 횟수 확인을 모두 통과한 고객


# 요청 예: POST /chat, 헤더 X-API-Key: hong-key, 본문 {"question": "엑셀을 배우고 싶어요"}
# TODO 9: POST /chat 요청을 받는 데코레이터를 적습니다
@app.post("/chat")
def chat(customer: AllowedCustomerDep, request: CheckedRequestDep, chatbot: ChatbotDep, books: BooksDep, connection: ConnectionDep) -> ChatResponse:
    """고객 확인, 질문 횟수 확인, 질문 검사를 통과한 질문에만 답하고, 질문과 답을 저장합니다."""
    # TODO 9: 챗봇에 질문과 books 를 넘겨 답을 받습니다. 질문과 답을 chats 테이블에 저장하고 commit 한 뒤 ChatResponse 로 답합니다
    # SQL: INSERT INTO chats (customer_number, question, answer) VALUES (?, ?, ?)
    answer = chatbot.answer(request.question, books)

    # 요청과 답변에 대해서 DB에 저장
    connection.execute("INSERT INTO chats (customer_number, question, answer) VALUES (?, ?, ?)", (customer['customer_number'], request.question, answer))
    connection.commit()
    return ChatResponse(answer=answer)


# 요청 예: GET /chats, 헤더 X-API-Key: hong-key
# TODO 10: GET /chats 요청을 받는 데코레이터를 적습니다
@app.get("/chats")
def read_my_chats(customer: CustomerDep, connection: ConnectionDep):
    """키의 주인이 나눈 대화만 돌려줍니다."""
    # TODO 10: chats 테이블에서 이 고객의 대화를 모두 읽어 돌려줍니다
    # SQL: SELECT question, answer FROM chats WHERE customer_number = ? ORDER BY chat_number
    result = connection.execute("SELECT question, answer FROM chats WHERE customer_number = ? ORDER BY chat_number", (customer['customer_number'])).fetchall()
    print(f"ddd: {customer['customer_number']}")
    return result
