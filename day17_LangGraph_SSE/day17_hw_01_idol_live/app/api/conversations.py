"""로그인한 팬의 아이돌 대화와 대화 기록 API입니다."""

import logging
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.sse import EventSourceResponse, ServerSentEvent

from app.api.deps import ConnectionDep, CurrentUserDep
from app.api.schemas import ConversationMessage, MessageRequest
from app.core.deps import AgentRegistryDep
from app.db.connection import open_connection
from app.services import chat_service, idol_service

router = APIRouter(tags=["대화·메모"])
logger = logging.getLogger(__name__)


def validate_stream_message(
    idol_id: int,
    body: MessageRequest,
    connection: ConnectionDep,
) -> str:
    """SSE 응답이 열리기 전에 아이돌과 메시지를 검증합니다."""
    if idol_service.find_idol(connection, idol_id) is None:
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다.")
    if not body.message.strip():
        raise HTTPException(status_code=422, detail="말은 공백만 보낼 수 없습니다.")
    return body.message.strip()


@router.post(
    "/idols/{idol_id}/messages",
    response_model=ConversationMessage,
    status_code=status.HTTP_201_CREATED,
)
def send_message(
    idol_id: int,
    body: MessageRequest,
    connection: ConnectionDep,
    current_user: CurrentUserDep,
    registry: AgentRegistryDep,
) -> ConversationMessage:
    """아이돌 에이전트에게 말을 보내고 저장된 답을 돌려줍니다."""
    if idol_service.find_idol(connection, idol_id) is None:
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다.")
    if not body.message.strip():
        raise HTTPException(status_code=422, detail="말은 공백만 보낼 수 없습니다.")
    result = chat_service.chat(
        connection, registry, current_user.user_id, idol_id, body.message.strip()
    )
    return ConversationMessage(**result)


@router.post(
    "/idols/{idol_id}/messages/stream",
    response_class=EventSourceResponse,
)
async def stream_message(
    idol_id: int,
    message: Annotated[str, Depends(validate_stream_message)],
    current_user: CurrentUserDep,
    registry: AgentRegistryDep,
) -> AsyncIterator[ServerSentEvent]:
    """아이돌 답을 status, text, done SSE 이벤트로 보냅니다."""
    connection = open_connection()
    try:
        async for event_name, data in chat_service.stream_chat(
            connection,
            registry,
            current_user.user_id,
            idol_id,
            message,
        ):
            yield ServerSentEvent(event=event_name, data=data)
    except Exception:
        logger.exception(
            "stream_chat_failed user_id=%s idol_id=%s",
            current_user.user_id,
            idol_id,
        )
    finally:
        connection.close()


@router.get(
    "/idols/{idol_id}/messages", response_model=list[ConversationMessage]
)
def read_messages(
    idol_id: int, connection: ConnectionDep, current_user: CurrentUserDep
) -> list[ConversationMessage]:
    """로그인한 팬과 아이돌 사이의 전체 대화를 시간순으로 돌려줍니다."""
    if idol_service.find_idol(connection, idol_id) is None:
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다.")
    rows = chat_service.read_history(connection, current_user.user_id, idol_id)
    return [ConversationMessage(**row) for row in rows]
