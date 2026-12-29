"""온라인 서점의 상담 그래프입니다. 완성된 코드이고, 이 그래프를 01_mock_test.py 에서 테스트합니다.

질문하기: uv run python bookstore_graph.py "주문한 책 언제 와요?" "소설 추천해 줘"  (질문마다 Jev 가 유형을 고르고 Solar 가 답합니다)

배송 문의:   질문 분류 → 배송 조회 → 답 쓰기
책 추천:     질문 분류 → 책 찾기 → 답 쓰기
상담원 연결: 질문 분류 → 상담원 연결
"""

import logging
import os
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path
from typing import Annotated, Any, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.runnables import Runnable
from langchain_typesafe import Choice, TypeSafeClassifier
from langchain_upstage import ChatUpstage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import SecretStr

logger = logging.getLogger(__name__)
DB_PATH = Path(__file__).parent / "bookstore.db"
CUSTOMER_NUMBER = 1  # 질문한 고객의 번호입니다. 1번은 홍길동입니다
STAFF_MESSAGE = "상담원에게 연결했습니다. 잠시만 기다려 주십시오."
SORRY_MESSAGE = "지금은 답을 드리기 어렵습니다. 잠시 뒤에 다시 물어봐 주십시오."

QUESTION_TYPE = {  # Jev 에 보낼 선택지 질문입니다. 질문 이름: Choice(질문, {선택지: 뜻})
    "question_type": Choice(
        instructions="온라인 서점에 온 고객의 질문은 어떤 유형인가?",
        criteria={
            "배송 문의": "주문한 책의 배송 상태나 도착 날짜를 묻는 질문",
            "책 추천": "읽을 책을 추천해 달라는 질문",
            "상담원 연결": "사람과 이야기하고 싶다는 말, 환불이나 파손처럼 직원이 처리해야 하는 일",
        },
    )
}

ANSWER_PROMPT = """온라인 서점의 상담원입니다. 아래 [찾은 내용]에만 근거해 한국어 존댓말 두세 문장으로 답합니다.
찾은 내용에 없는 것은 확인할 수 없다고 말합니다.

[찾은 내용]
{found}"""


class State(TypedDict):
    """대화 메시지, 질문 유형, DB 에서 찾은 내용입니다."""

    messages: Annotated[list, add_messages]
    question_type: str
    found: str


# ---------- 모델을 호출하지 않는 노드 ----------
def read_rows(sql: str, values: tuple = ()) -> list[tuple]:
    """서점 DB 에서 SQL 의 결과를 모두 읽습니다."""
    with closing(sqlite3.connect(DB_PATH)) as connection:  # 오류가 나도 연결을 닫습니다
        return connection.execute(sql, values).fetchall()


def find_orders(state: State) -> dict[str, Any]:
    """배송 조회 노드: 질문한 고객의 주문만 찾습니다."""
    time.sleep(1)  # 택배사의 답을 기다리는 시간을 1초 쉬기로 대신합니다
    rows = read_rows("SELECT title, status, arrival_date FROM orders WHERE customer_number = ?", (CUSTOMER_NUMBER,))
    return {"found": "\n".join(f"{title}: {status}, 도착 날짜 {arrival_date}" for title, status, arrival_date in rows)}


def find_books(state: State) -> dict[str, Any]:
    """책 찾기 노드: 재고가 있는 책만 찾습니다."""
    rows = read_rows("SELECT title, category, price FROM books WHERE stock > 0")
    return {"found": "\n".join(f"{title}: {category}, {price}원" for title, category, price in rows)}


def connect_staff(state: State) -> dict[str, Any]:
    """상담원 연결 노드: 정해 둔 문장으로 답합니다."""
    return {"messages": [AIMessage(STAFF_MESSAGE)]}


# ---------- 그래프 만들기 ----------
# 분류기와 답 모델을 함수 안에서 만들지 않고 인자로 받습니다. 그래서 테스트할 때 Mock 모델로 바꿔 넣을 수 있습니다
def build_graph(classifier: Runnable, llm: Runnable) -> Any:
    """질문 유형을 고르는 분류기와 답을 쓰는 모델을 받아 상담 그래프를 만듭니다."""

    def classify_question(state: State) -> dict[str, Any]:
        """질문 분류 노드: 마지막 질문의 유형을 고릅니다. 분류기에서 오류가 나면 상담원 연결로 정합니다."""
        try:
            result = classifier.invoke({"state": state["messages"][-1].text, "questions": QUESTION_TYPE})
            return {"question_type": result.choices["question_type"].choice}  # 고른 선택지 하나
        except Exception as error:  # 시간 초과, 사용량 초과 같은 오류
            logger.warning("질문을 분류하지 못했습니다: %r", error)  # 원인을 알 수 있게 로그에 남깁니다
            return {"question_type": "상담원 연결"}

    def write_answer(state: State) -> dict[str, Any]:
        """답 쓰기 노드: 찾은 내용에 근거해 답합니다. 모델이 오류를 내면 사과 문장으로 답합니다."""
        try:
            answer = llm.invoke([SystemMessage(ANSWER_PROMPT.format(found=state["found"])), *state["messages"]])
        except Exception as error:
            logger.warning("답을 쓰지 못했습니다: %r", error)
            return {"messages": [AIMessage(SORRY_MESSAGE)]}
        return {"messages": [answer]}

    builder = StateGraph(State)
    builder.add_node("classify_question", classify_question)
    builder.add_node("find_orders", find_orders)
    builder.add_node("find_books", find_books)
    builder.add_node("connect_staff", connect_staff)
    builder.add_node("write_answer", write_answer)

    builder.add_edge(START, "classify_question")
    builder.add_conditional_edges(
        "classify_question",
        lambda state: state["question_type"],
        {"배송 문의": "find_orders", "책 추천": "find_books", "상담원 연결": "connect_staff"},  # 질문 유형: 다음 노드
    )
    builder.add_edge("find_orders", "write_answer")
    builder.add_edge("find_books", "write_answer")
    builder.add_edge("write_answer", END)
    builder.add_edge("connect_staff", END)
    return builder.compile()


# ---------- 진짜 모델 만들기 ----------
def read_key(name: str) -> str:
    """.env 에서 키를 읽습니다."""
    load_dotenv()  # 이 폴더에서 위로 올라가며 .env 를 찾아 읽습니다
    key = os.getenv(name)
    if not key:
        raise RuntimeError(f"{name} 를 찾지 못했습니다. 저장소 맨 위 .env 에 {name}=키 한 줄을 적습니다.")
    return key


def get_classifier() -> TypeSafeClassifier:
    """질문 유형을 고르는 Jev 를 만듭니다."""
    return TypeSafeClassifier(model="jev", api_key=read_key("TIMELY_API_KEY"), base_url="https://api.timelyrouter.ai", timeout=25)


def get_llm() -> ChatUpstage:
    """답을 쓰는 Solar 모델을 만듭니다."""
    # 응답을 25초까지 기다리고, 실패하면 한 번만 더 보냅니다
    return ChatUpstage(model="solar-mini-4-5", api_key=SecretStr(read_key("UPSTAGE_API_KEY")), temperature=0, timeout=25, max_retries=1)


# ---------- 진짜 모델에 질문하기 ----------
def ask(graph: Any, question: str) -> None:
    """만들어 둔 그래프에 질문을 보내고, 지난 노드와 노드가 돌려준 값을 출력합니다."""
    print(f"질문: {question}")
    for step in graph.stream({"messages": [HumanMessage(question)]}, stream_mode="updates"):  # 노드가 끝날 때마다 하나씩 받습니다
        for name, value in step.items():
            print(f"[{name}]", value["messages"][-1].text if "messages" in value else value)


if __name__ == "__main__":
    # 모델과 그래프는 한 번만 만들고, 모든 질문에 함께 씁니다
    graph = build_graph(get_classifier(), get_llm())
    for question in sys.argv[1:] or ["주문한 책 언제 와요?"]:
        ask(graph, question)
