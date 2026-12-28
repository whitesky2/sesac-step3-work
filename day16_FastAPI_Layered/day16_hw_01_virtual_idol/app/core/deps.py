"""앱 시작 때 준비한 아이돌 에이전트에 접근하는 의존성입니다."""

from typing import Annotated

from fastapi import Depends, Request

from app.agents.registry import AgentRegistry


def get_agent_registry(request: Request) -> AgentRegistry:
    return request.app.state.agent_registry


AgentRegistryDep = Annotated[AgentRegistry, Depends(get_agent_registry)]
