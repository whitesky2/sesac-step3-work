"""서비스 계층: 상담입니다. 에이전트에 질문을 보내고 답을 받습니다."""

import logging
import sqlite3

from langchain_core.messages import HumanMessage

from app.agents.shop_agent import Agent
from app.agents.tools import ShopContext

logger = logging.getLogger(__name__)


# ---------- 예시: 에이전트에 질문하기 ----------
def answer(agent: Agent, connection: sqlite3.Connection, user_number: int, question: str) -> str:
    """질문을 에이전트에 보내고 마지막 메시지의 글을 돌려줍니다."""
    logger.info("에이전트에 질문을 보냅니다")
    result = agent.invoke(
        {"messages": [HumanMessage(question)]},
        context=ShopContext(connection=connection, user_number=user_number),  # 도구가 쓸 DB 연결과 회원 번호
    )
    return result["messages"][-1].text
