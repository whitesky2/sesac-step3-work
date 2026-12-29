"""에이전트 계층: 일정 찾기, 메모 저장, 사진 보내기 도구를 가진 챗봇 에이전트입니다."""

from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain_core.language_models import BaseChatModel
from langgraph.graph.state import CompiledStateGraph

from app.agents.tools import ChatContext, find_schedules, save_memo, send_photo

__all__ = ["Agent", "ChatContext", "build_agent"]
Agent = CompiledStateGraph[Any, Any, Any, Any]


def build_agent(llm: BaseChatModel, run_limit: int) -> Agent:
    """에이전트 하나를 모든 아이돌이 함께 씁니다. 아이돌마다 다른 프롬프트는 요청할 때 넣습니다."""
    return create_agent(llm, [find_schedules, save_memo, send_photo], context_schema=ChatContext, middleware=[ModelCallLimitMiddleware(run_limit=run_limit)])
