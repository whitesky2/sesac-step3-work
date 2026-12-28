"""앱 수명 동안 공유하는 모델과 아이돌별 에이전트를 만듭니다."""

import sqlite3
from dataclasses import dataclass
from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain_core.language_models import BaseChatModel
from langchain_upstage import ChatUpstage

from app.agents.prompts import build_system_prompt
from app.agents.tools import AgentContext, find_next_schedule, remember_fan, send_photo
from app.core.config import Settings
from app.db import idol_store


@dataclass(frozen=True)
class IdolAgent:
    profile_image: str
    graph: Any


@dataclass(frozen=True)
class AgentRegistry:
    agents: dict[int, IdolAgent]
    codex_timeout_seconds: int


def create_registry(
    settings: Settings, connection: sqlite3.Connection
) -> AgentRegistry:
    """모델 한 개와 아이돌마다 말투가 다른 에이전트를 시작 때 구성합니다."""
    model: BaseChatModel = ChatUpstage(
        model="solar-mini-4-5", api_key=settings.upstage_api_key
    )
    agents: dict[int, IdolAgent] = {}
    for idol in idol_store.find_all_profiles(connection):
        graph = create_agent(
            model=model,
            tools=[find_next_schedule, remember_fan, send_photo],
            system_prompt=build_system_prompt(dict(idol)),
            context_schema=AgentContext,
            middleware=[ModelCallLimitMiddleware(run_limit=4)],
        )
        agents[idol["idol_id"]] = IdolAgent(
            profile_image=idol["image"], graph=graph
        )
    return AgentRegistry(agents=agents, codex_timeout_seconds=settings.codex_timeout_seconds)
