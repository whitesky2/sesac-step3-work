"""3단계: SSE 로 답을 만드는 대로 보냅니다.

배우는 것: 이벤트를 하나씩 보내는 방법, 그래프의 진행 상황과 모델의 글을 나눠 받는 방법
직접 하기: 그래프의 진행 상황 알리기(TODO 6), 책 소개를 쓰는 대로 보내기(TODO 7), 오류를 이벤트로 알리기(TODO 8)

실행: uv run uvicorn 03_sse:app --reload
보기: 크롬 주소창에 http://127.0.0.1:8000/count/stream 을 넣거나, 다른 터미널에서 uv run python measure.py /count/stream
"""

import asyncio
import json
import logging
from collections.abc import AsyncIterable
from typing import Annotated, Any

from bookstore_graph import build_graph, get_classifier, get_llm, read_rows
from fastapi import Depends, FastAPI, HTTPException
from fastapi.sse import EventSourceResponse, ServerSentEvent
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import HumanMessage
from langchain_upstage import ChatUpstage

logger = logging.getLogger(__name__)
app = FastAPI(title="온라인 서점")


# ---------- 설명: SSE 와 이벤트 ----------
# SSE(Server-Sent Events): 서버가 응답 하나를 열어 두고 이벤트를 차례로 보내는 방식입니다
# 이벤트: 서버가 보내는 소식 한 건입니다. 종류(event)와 내용(data)으로 이루어집니다
# EventSourceResponse: SSE 로 보내는 응답입니다. 데코레이터의 response_class 에 적으면 Content-Type: text/event-stream 헤더도 들어갑니다
# ServerSentEvent: 이벤트 한 건을 만듭니다. event 에 종류를, raw_data 에 내용을 넣습니다
# yield: 값을 하나 보내고 함수를 이어서 실행합니다. return 과 달리 여러 번 보낼 수 있습니다

# ---------- 예시 1: 0.5초마다 이벤트 보내기 ----------
# 요청 예: GET /count/stream
# 응답 예: event: token
#          data: {"text": "1번째 글"}
def make_event(name: str, data: dict[str, Any]) -> ServerSentEvent:
    """내용을 JSON 글로 바꿔 이벤트 한 건을 만듭니다."""
    return ServerSentEvent(event=name, raw_data=json.dumps(data, ensure_ascii=False))  # ensure_ascii=False: 한글을 그대로 둡니다


@app.get("/count/stream", response_class=EventSourceResponse)
async def stream_count() -> AsyncIterable[ServerSentEvent]:
    """token 이벤트를 다섯 번 보내고 done 이벤트로 끝을 알립니다."""
    for number in range(1, 6):
        await asyncio.sleep(0.5)
        yield make_event("token", {"text": f"{number}번째 글"})
    yield make_event("done", {})


# ---------- 설명: 스트리밍을 시작하기 전에 404 로 답하기 ----------
# 이벤트를 보내기 시작하면 상태 코드 200 을 이미 보낸 뒤라 404 로 바꿀 수 없습니다. 그래서 의존성에서 먼저 확인합니다

# ---------- 예시 2: 답을 한 번에 보내기 ----------
def make_intro_prompt(book_number: int) -> str:
    """책을 찾아 모델에 보낼 요청을 만듭니다. 없는 책이면 스트리밍을 시작하기 전에 404 로 답합니다."""
    rows = read_rows("SELECT title, category FROM books WHERE book_number = ?", (book_number,))
    if not rows:
        raise HTTPException(status_code=404, detail=f"{book_number}번 책을 찾을 수 없습니다.")
    title, category = rows[0]
    return f"온라인 서점에 올릴 책 소개를 열 문단으로 길게 씁니다. 문단마다 다섯 문장 이상 쓰고, 제목이나 별표 같은 기호는 쓰지 않습니다. 책 제목은 '{title}', 분야는 {category}입니다."


LLMDep = Annotated[ChatUpstage, Depends(get_llm, scope="lifespan")]  # 앱이 켜질 때 한 번 만든 모델
PromptDep = Annotated[str, Depends(make_intro_prompt)]


# 요청 예: GET /books/12/intro
@app.get("/books/{book_number}/intro")
async def read_intro(prompt: PromptDep, llm: LLMDep) -> dict[str, str]:
    """책 소개를 다 쓴 뒤 한 번에 보냅니다."""
    answer = await llm.ainvoke(prompt)
    return {"text": answer.text}


# ---------- 예시 3: 안내를 먼저 보내고 결과 보내기 ----------
# 요청 예: GET /orders/501/delivery/stream
# 응답 예: event: status
#          data: {"text": "배송 상태를 확인하고 있습니다"}
#
#          event: done
#          data: {"title": "쉽게 배우는 AI", "status": "배송 중", "arrival_date": "2026-12-31"}
def find_order(order_number: int) -> dict[str, str]:
    """주문을 찾습니다. 없는 주문이면 스트리밍을 시작하기 전에 404 로 답합니다."""
    rows = read_rows("SELECT title, status, arrival_date FROM orders WHERE order_number = ?", (order_number,))
    if not rows:
        raise HTTPException(status_code=404, detail=f"{order_number}번 주문을 찾을 수 없습니다.")
    title, status, arrival_date = rows[0]
    return {"title": title, "status": status, "arrival_date": arrival_date}


@app.get("/orders/{order_number}/delivery/stream", response_class=EventSourceResponse)
async def stream_delivery(order: Annotated[dict[str, str], Depends(find_order)]) -> AsyncIterable[ServerSentEvent]:
    """지금 하는 일을 status 이벤트로 먼저 알리고, 1초 뒤에 배송 상태를 보냅니다."""
    yield make_event("status", {"text": "배송 상태를 확인하고 있습니다"})
    await asyncio.sleep(1)  # 택배사의 답을 기다리는 시간을 대신합니다
    yield make_event("done", order)


# ---------- 설명: 그래프의 진행 상황 ----------
# graph.astream(입력, stream_mode="updates"): 노드가 끝날 때마다 {노드 이름: 노드가 돌려준 값} 을 하나씩 돌려줍니다
# async for: 값을 하나씩 받는 반복문입니다. 다음 값을 기다리는 동안 서버가 다른 작업을 할 수 있습니다
# 쓰는 법: async for step in graph.astream(입력, stream_mode="updates"):  → step 은 {"find_orders": {"found": "..."}} 처럼 옵니다
#              for name, value in step.items():  → name 은 노드 이름, value 는 노드가 돌려준 값입니다

# ---------- 예시 4: 상담 그래프와 노드마다 알릴 말 ----------
def get_graph(llm: LLMDep) -> Any:
    """앱이 켜질 때 1단계의 상담 그래프에 Jev 와 Solar 를 넣어 한 번 만듭니다."""
    return build_graph(get_classifier(), llm)


GraphDep = Annotated[Any, Depends(get_graph, scope="lifespan")]

STATUS_TEXT = {  # 방금 끝난 노드: 고객에게 알릴 말
    "classify_question": "질문을 확인했습니다",
    "find_orders": "주문을 찾았습니다. 답을 쓰고 있습니다",
    "find_books": "책을 찾았습니다. 답을 쓰고 있습니다",
}


# ---------- 직접 하기: 그래프의 진행 상황 알리기 ----------
# 요청 예: GET /chat/stream?question=주문한 책 언제 와요?
# 응답 예: event: status
#          data: {"text": "질문을 확인했습니다"}
#
#          event: status
#          data: {"text": "주문을 찾았습니다. 답을 쓰고 있습니다"}
#
#          event: done
#          data: {"answer": "쉽게 배우는 AI 는 12월 31일에 도착합니다."}
# TODO 6: GET /chat/stream 요청을 받는 데코레이터를 적습니다. response_class 에 EventSourceResponse 를 넣습니다
@app.get("/chat/stream", response_class=EventSourceResponse)
async def stream_chat(question: str, graph: GraphDep) -> AsyncIterable[ServerSentEvent]:
    """노드가 끝날 때마다 status 이벤트로 알리고, 답은 done 이벤트로 보냅니다."""
    # TODO 6: 위의 쓰는 법대로 graph.astream 의 값을 하나씩 받습니다. 입력은 {"messages": [HumanMessage(question)]} 입니다
    # name 이 STATUS_TEXT 에 있으면 yield 로 "status" 이벤트를 보냅니다. 내용은 {"text": STATUS_TEXT[name]} 입니다
    # 없으면 답을 만든 노드입니다. "done" 이벤트를 보냅니다. 내용은 {"answer": value["messages"][-1].text} 입니다
    async for step in graph.astream({"messages": [HumanMessage(question)]}, stream_mode="updates"):
        # step의 key값은 노드 이름, value에는 메시지 정보가 있음
        for name, value in step.items():
            if name in STATUS_TEXT:
                yield make_event('status', {'text': STATUS_TEXT[name]})
            else:
                yield make_event('done', {'answer': value['messages'][-1].text})


# ---------- 설명: 모델의 답을 나눠 받기 ----------
# llm.astream: 모델이 답을 쓰는 대로 글을 조금씩 돌려주는 함수입니다
# 쓰는 법: async for chunk in llm.astream(요청):  → 들여 쓴 줄에서 chunk.text 로 글을 꺼냅니다

# ---------- 직접 하기: 답을 쓰는 대로 보내기 ----------
# 요청 예: GET /books/12/intro/stream
# 응답 예: event: token
#          data: {"text": "이 책은"}
#
#          event: done
#          data: {}
# TODO 7: 위의 요청을 받는 데코레이터를 적습니다. 주소의 책 번호 자리에는 {book_number} 를 적고, response_class 에 EventSourceResponse 를 넣습니다
@app.get("/books/{book_number}/intro/stream", response_class=EventSourceResponse)
async def stream_intro(prompt: PromptDep, llm: LLMDep) -> AsyncIterable[ServerSentEvent]:
    """책 소개를 쓰는 대로 token 이벤트로 보내고, 끝나면 done 이벤트를 보냅니다."""
    # TODO 7: async for 로 llm.astream(prompt) 의 값을 하나씩 받습니다
    # 받은 값의 .text 가 비어 있지 않으면 make_event 로 token 이벤트를 만들어 yield 로 보냅니다. 내용은 {"text": 글} 입니다
    # 반복이 끝나면 done 이벤트를 보냅니다. 내용은 {} 입니다
    async for chunk in llm.astream(prompt):
        if chunk.text:
            yield make_event("token", {'text': chunk.text})
    yield make_event("done", {})


# ---------- 설명: 이벤트를 보내다 오류가 날 때 ----------
# 이벤트를 보내기 시작한 뒤에는 상태 코드를 바꿀 수 없습니다. 그래서 오류도 이벤트로 알립니다
# 알리지 않으면 고객은 답이 끝난 것인지 중간에 끊긴 것인지 알 수 없습니다

# ---------- 예시 5: 글을 쓰다 오류를 내는 Mock 모델 ----------
# sleep: 글자 사이에 기다리는 시간(초)입니다. error_on_chunk_number: 몇 번째 글자에서 오류를 낼지 정합니다
BROKEN_LLM = FakeListChatModel(responses=["이 책은 파이썬을 처음 배우는 분에게 알맞습니다."], sleep=0.2, error_on_chunk_number=10)


# ---------- 직접 하기: 오류를 이벤트로 알리기 ----------
# 요청 예: GET /broken/stream
# 응답 예: event: token
#          data: {"text": "이"}
#
#          event: error
#          data: {"text": "답을 끝까지 보내지 못했습니다. 잠시 뒤에 다시 시도해 주십시오."}
@app.get("/broken/stream", response_class=EventSourceResponse)
async def stream_broken() -> AsyncIterable[ServerSentEvent]:
    """모델이 글을 쓰다 오류를 내면 error 이벤트로 알립니다."""
    # TODO 8: 아래 세 줄을 try 안에 넣고, except Exception as error 에서 로그를 남긴 뒤 "error" 이벤트를 보냅니다
    # 로그: logger.error("답을 끝까지 쓰지 못했습니다: %r", error)
    # "error" 이벤트의 내용: {"text": "답을 끝까지 보내지 못했습니다. 잠시 뒤에 다시 시도해 주십시오."}
    try:
        async for chunk in BROKEN_LLM.astream("책을 소개해 줘"):
            yield make_event("token", {"text": chunk.text})
        yield make_event("done", {})
    except Exception as error:
        logger.error("답을 끝까지 쓰지 못했습니다: %r", error)
        yield make_event("error", {'text': '답을 끝까지 보내지 못했습니다. 잠시 뒤에 다시 시도해 주세요.'})
