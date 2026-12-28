"""에이전트 계층: 상품과 주문을 찾는 도구를 가진 상담 에이전트를 만듭니다."""

import logging
from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain_core.language_models import BaseChatModel
from langgraph.graph.state import CompiledStateGraph

from app.agents.prompts import AGENT_PROMPT
from app.agents.tools import ShopContext, find_category_products, get_my_orders

logger = logging.getLogger(__name__)

Agent = CompiledStateGraph[Any, Any, Any, Any]  # create_agent 가 돌려주는 에이전트의 타입


# ---------- 예시: 에이전트 만들기 ----------
def build_agent(llm: BaseChatModel, run_limit: int) -> Agent:
    """모델과 도구 둘로 에이전트를 만듭니다. 질문 하나에 모델을 run_limit 번까지 부릅니다."""
    logger.info("에이전트를 만듭니다(모델 호출 상한 %s번)", run_limit)
    return create_agent(
        llm,
        [find_category_products, get_my_orders],
        system_prompt=AGENT_PROMPT,
        middleware=[ModelCallLimitMiddleware(run_limit=run_limit)],  # 모델 호출 횟수를 제한합니다
        context_schema=ShopContext,  # 도구에 넘겨줄 실행 컨텍스트의 형식
    )
