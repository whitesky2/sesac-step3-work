"""2단계: 답을 기다리는 동안 다른 요청도 처리하는 비동기 서버를 만듭니다.

배우는 것: 요청 다섯 개가 동시에 올 때, 동기 호출과 비동기 호출의 처리 시간이 얼마나 다른지
직접 하기: 다른 요청을 멈추는 코드를 await 로 고치기(TODO 4), Solar 의 답을 await 로 받는 책 추천 만들기(TODO 5)

실행: uv run uvicorn 02_async:app
측정: 다른 터미널에서 uv run python measure.py /sync 5
"""

import asyncio
import time
from typing import Annotated

from bookstore_graph import get_llm
from fastapi import Depends, FastAPI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_upstage import ChatUpstage

app = FastAPI(title="온라인 서점")


# ---------- 설명: 동기, 비동기와 Event Loop ----------
# 동기: 앞의 일이 끝날 때까지 기다렸다가 다음 일을 하는 방식입니다
# 비동기: 한 일의 결과를 기다리는 동안 다른 일을 하는 방식입니다
# Event Loop: 한 작업이 기다리는 동안 다른 작업을 실행하는 프로그램입니다. 한순간에 실행하는 작업은 하나입니다
# 아래 두 함수는 모델의 답을 기다리는 시간을 2초 쉬기로 대신합니다. 기다리는 줄 하나만 다릅니다

# ---------- 예시 1: 동기 호출로 기다리기 (잘못된 예) ----------
# async def 함수는 Event Loop 에서 실행합니다. 동기 호출로 기다리면 Event Loop 가 멈춰 다른 요청도 기다립니다
@app.get("/sync")
async def wait_sync() -> dict[str, str]:
    """Event Loop 를 멈춘 채 2초를 기다립니다."""
    time.sleep(2)
    return {"answer": "sync"}


# ---------- 예시 2: 비동기 호출로 기다리기 ----------
# await: 결과를 기다리는 동안 Event Loop 가 다른 작업을 실행하게 합니다. async def 함수 안에서만 씁니다
@app.get("/async")
async def wait_async() -> dict[str, str]:
    """다른 요청을 처리하게 두고 2초를 기다립니다."""
    await asyncio.sleep(2)
    return {"answer": "async"}


# ---------- 직접 하기: 다른 요청을 멈추는 코드 고치기 ----------
# 요청 예: GET /delivery
# 응답 예: {"status": "배송 중"}
@app.get("/delivery")
async def ask_delivery() -> dict[str, str]:
    """택배사에 배송 상태를 묻습니다. 답을 기다리는 시간은 2초 쉬기로 대신합니다."""
    # TODO 4: 한 고객의 답을 기다리는 동안 다른 고객의 요청도 처리하도록, 아래 줄을 await 로 고칩니다
    # 함수: asyncio.sleep(초)
    await asyncio.sleep(2)
    return {"status": "배송 중"}


# ---------- 예시 3: 모델은 앱이 켜질 때 한 번 ----------
# get_llm: Solar 모델을 만드는 함수입니다(bookstore_graph.py)
# scope="lifespan": 앱이 켜질 때 모델을 한 번 만들고, 앱이 꺼질 때까지 모든 요청이 함께 씁니다
LLMDep = Annotated[ChatUpstage, Depends(get_llm, scope="lifespan")]

RECOMMEND_PROMPT = """온라인 서점의 상담원입니다. 아래 책 가운데 고객에게 맞는 책 한 권을 골라, 이유와 함께 존댓말 두 문장으로 추천합니다.
- 처음 만나는 파이썬(프로그래밍), 쉽게 배우는 AI(프로그래밍), 그림으로 보는 통계(데이터), 겨울 여행(소설)"""


# ---------- 설명: 모델의 동기 호출과 비동기 호출 ----------
# llm.invoke(메시지 리스트): 동기 호출입니다. async def 안에서 쓰면 답이 올 때까지 Event Loop 가 멈춥니다
# await llm.ainvoke(메시지 리스트): 비동기 호출입니다. 답을 기다리는 동안 다른 요청을 처리할 수 있습니다. 이름 앞의 a 는 async 를 뜻합니다
# 쓰는 법: answer = await llm.ainvoke(메시지 리스트)  → 답의 글은 answer.text 에 있습니다

# ---------- 직접 하기: 기다리는 동안 다른 요청을 받는 책 추천 ----------
# 요청 예: GET /recommend?question=프로그래밍을 처음 배워요
# 응답 예: {"answer": "처음 만나는 파이썬을 추천합니다. ..."}
@app.get("/recommend")
async def recommend_book(question: str, llm: LLMDep) -> dict[str, str]:
    """질문에 맞는 책을 Solar 가 추천합니다."""
    # TODO 5: await 와 llm.ainvoke 로 답을 받아, 답의 .text 를 {"answer": 글} 로 돌려줍니다
    # 메시지 리스트: [SystemMessage(RECOMMEND_PROMPT), HumanMessage(question)]
    answer = await llm.ainvoke([SystemMessage(RECOMMEND_PROMPT), HumanMessage(question)])
    return {'answer': answer.text}
