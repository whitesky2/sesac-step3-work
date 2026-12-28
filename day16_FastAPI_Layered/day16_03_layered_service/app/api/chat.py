"""API 계층: 상담 엔드포인트입니다. 로그인한 회원의 질문만 에이전트에 보냅니다."""

import logging

from fastapi import APIRouter

from app.api.deps import ConnectionDep, UserDep
from app.api.schemas import ChatRequest, ChatResponse
from app.core.deps import AgentDep
from app.services import chat_service

logger = logging.getLogger(__name__)
router = APIRouter(tags=["상담"])


# ---------- 예시: 에이전트로 답하기 ----------
# 요청 예: POST /chat, 헤더 Authorization: Bearer 토큰, 본문 {"question": "재고가 있는 의자를 추천해 줘"}
# 로그인하지 않은 요청은 401, 빈 질문은 422 입니다. 둘 다 이 함수가 실행되지 않아 모델을 부르지 않습니다
@router.post("/chat")
def chat(request: ChatRequest, user: UserDep, connection: ConnectionDep, agent: AgentDep) -> ChatResponse:
    """질문을 서비스 계층에 넘겨 답을 받습니다."""
    logger.info("POST /chat 질문을 받았습니다")
    return ChatResponse(answer=chat_service.answer(agent, connection, user["user_number"], request.question))
