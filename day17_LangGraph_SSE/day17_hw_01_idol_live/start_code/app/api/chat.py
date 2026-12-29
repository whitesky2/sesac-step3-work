"""API 계층: 팬의 말을 받아 아이돌의 답과 사진을 돌려주는 엔드포인트입니다."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import UserDep
from app.api.schemas import ChatRequest, ChatResponse
from app.core.deps import AgentDep, SettingsDep
from app.services import chat_service, idol_service

router = APIRouter(tags=["대화"])


# 에이전트 앞에서 막는 검사: 없는 아이돌에게 보낸 말은 모델을 부르지 않고 404 로 답합니다
def check_idol(request: ChatRequest) -> ChatRequest:
    """요청의 아이돌이 있는지 확인합니다."""
    if idol_service.get_idol(request.idol_number) is None:
        raise HTTPException(status_code=404, detail=f"{request.idol_number}번 아이돌을 찾을 수 없습니다.")
    return request


CheckedRequestDep = Annotated[ChatRequest, Depends(check_idol)]


@router.post("/chat", response_model=ChatResponse)
def chat(user: UserDep, request: CheckedRequestDep, agent: AgentDep, settings: SettingsDep) -> dict[str, Any]:
    """로그인과 아이돌을 확인한 뒤, 고른 아이돌의 답을 돌려줍니다."""
    return chat_service.answer(agent, user, request.idol_number, request.message, settings.photo_limit)
