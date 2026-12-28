"""공용: lifespan 의존성입니다. 앱이 켜질 때 설정, 모델, 에이전트를 한 번 만들고 앱이 꺼질 때까지 함께 씁니다.

lifespan 의존성(Depends(..., scope="lifespan"))은 앱이 켜져 있는 동안 결과를 함께 쓰는 의존성입니다. 다른 lifespan 의존성만 받을 수 있어 셋 모두 scope="lifespan" 입니다.
꺼질 때 정리할 것이 없으면 yield 대신 return 으로 돌려줍니다.
에이전트를 만들어 앱에 연결하는 곳이라, 공용 가운데 이 파일만 app/agents 를 import 합니다.
요청마다 필요한 DB 연결과 회원 확인은 app/api/deps.py 에 있습니다.
"""

import logging
from typing import Annotated

from fastapi import Depends
from langchain_core.language_models import BaseChatModel
from langchain_upstage import ChatUpstage

from app.agents.shop_agent import Agent, build_agent
from app.core.config import Settings

logger = logging.getLogger(__name__)


# ---------- 설명: 준비 순서 ----------
# get_settings(설정) → get_llm(모델) → get_agent(에이전트). 앞의 결과를 뒤의 함수가 인자로 받습니다

# ---------- 예시 1: 설정 ----------
def get_settings() -> Settings:
    """앱이 켜질 때 설정을 한 번 읽습니다."""
    logger.info("설정을 읽습니다")
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings, scope="lifespan")]


# ---------- 예시 2: 답 모델 ----------
def get_llm(settings: SettingsDep) -> BaseChatModel:
    """앱이 켜질 때 답 모델을 한 번 만들고 앱이 꺼질 때까지 씁니다."""
    logger.info("답 모델 %s 를 만듭니다", settings.answer_model)
    if settings.upstage_api_key is None:
        raise RuntimeError("UPSTAGE_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 에 UPSTAGE_API_KEY=키 한 줄을 적습니다.")
    return ChatUpstage(
        model=settings.answer_model,
        api_key=settings.upstage_api_key,  # .env 에서 읽은 키
        base_url="https://api.upstage.ai/v1",
        temperature=0,  # 답의 무작위성(0 이면 되도록 같은 답)
    )


LLMDep = Annotated[BaseChatModel, Depends(get_llm, scope="lifespan")]


# ---------- 예시 3: 에이전트 ----------
def get_agent(llm: LLMDep, settings: SettingsDep) -> Agent:
    """앱이 켜질 때 에이전트를 한 번 만듭니다."""
    return build_agent(llm, settings.model_call_limit)


# AgentDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 앱이 켜질 때 만들어 둔 에이전트를 넣어 줍니다
AgentDep = Annotated[Agent, Depends(get_agent, scope="lifespan")]
