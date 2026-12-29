"""공용: 앱이 켜질 때 한 번 만드는 lifespan 의존성(설정, 모델, 에이전트)입니다."""

from typing import Annotated

from fastapi import Depends
from langchain_core.language_models import BaseChatModel
from langchain_upstage import ChatUpstage

from app.agents.idol_agent import Agent, build_agent
from app.core.config import Settings


def get_settings() -> Settings:
    """앱이 켜질 때 설정을 한 번 읽습니다."""
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings, scope="lifespan")]


def get_llm(settings: SettingsDep) -> BaseChatModel:
    """앱이 켜질 때 답 모델을 한 번 만듭니다."""
    if settings.upstage_api_key is None:
        raise RuntimeError("UPSTAGE_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 를 봅니다.")
    return ChatUpstage(model=settings.answer_model, api_key=settings.upstage_api_key, base_url="https://api.upstage.ai/v1", temperature=0, timeout=25, max_retries=1)  # 응답을 25초까지 기다리고, 실패하면 한 번만 더 보냅니다


def get_agent(llm: Annotated[BaseChatModel, Depends(get_llm, scope="lifespan")], settings: SettingsDep) -> Agent:
    """앱이 켜질 때 챗봇 에이전트를 한 번 만듭니다."""
    return build_agent(llm, settings.model_call_limit)


AgentDep = Annotated[Agent, Depends(get_agent, scope="lifespan")]
