"""아이돌 에이전트가 사용할 일정·메모·사진 도구입니다."""

import json
import logging
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from langchain.tools import ToolRuntime, tool

from app.agents.photo_generator import PhotoGenerationError, generate_photo
from app.core.config import PROFILES_DIR, SERVICE_DIR
from app.db import conversation_store, memory_store, schedule_store
from app.db.connection import open_connection

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class AgentContext:
    """요청에서 서버가 결정해 도구에 전달하는 신뢰된 값입니다."""

    user_id: int
    idol_id: int
    profile_image: str
    codex_timeout_seconds: int


@tool
def find_next_schedule(runtime: ToolRuntime[AgentContext]) -> str:
    """현재 아이돌의 가장 가까운 예정 일정을 찾습니다."""
    logger.info("agent_tool=find_next_schedule idol_id=%s", runtime.context.idol_id)
    connection = open_connection()
    try:
        now = datetime.now(ZoneInfo("Asia/Seoul")).replace(tzinfo=None)
        row = schedule_store.find_next_schedule(
            connection, runtime.context.idol_id, now.isoformat(timespec="seconds")
        )
        if row is None:
            return "등록된 앞으로의 일정이 없습니다."
        return f"{row['starts_at']}에 {row['title']} ({row['kind']}) 일정이 있어요."
    finally:
        connection.close()


@tool
def remember_fan(content: str, runtime: ToolRuntime[AgentContext]) -> str:
    """팬이 말한 일상 근황이나 선호를 해당 팬의 메모로 저장합니다."""
    logger.info("agent_tool=remember_fan user_id=%s idol_id=%s", runtime.context.user_id, runtime.context.idol_id)
    safe_content = " ".join(content.split())[:300]
    if not safe_content:
        return "저장할 메모가 없습니다."
    connection = open_connection()
    try:
        memory_store.create_memory(
            connection,
            runtime.context.user_id,
            runtime.context.idol_id,
            safe_content,
        )
    finally:
        connection.close()
    return "팬에 대한 메모를 저장했습니다."


@tool
def send_photo(scene: str, runtime: ToolRuntime[AgentContext]) -> str:
    """프로필 인물과 같은 아이돌이 나오는 사진을 한 장 만듭니다."""
    logger.info("agent_tool=send_photo user_id=%s idol_id=%s", runtime.context.user_id, runtime.context.idol_id)
    day = datetime.now(ZoneInfo("Asia/Seoul")).date().isoformat()
    connection = open_connection()
    try:
        reserved = conversation_store.reserve_photo(
            connection, runtime.context.user_id, day
        )
    finally:
        connection.close()
    if not reserved:
        return json.dumps({"error": "하루 사진 요청은 세 장까지예요."}, ensure_ascii=False)

    try:
        path = generate_photo(
            scene=scene,
            profile_path=PROFILES_DIR / runtime.context.profile_image,
            photos_dir=SERVICE_DIR / "photos",
            timeout_seconds=runtime.context.codex_timeout_seconds,
        )
    except PhotoGenerationError:
        connection = open_connection()
        try:
            conversation_store.release_photo(connection, runtime.context.user_id, day)
        finally:
            connection.close()
        return json.dumps(
            {"error": "미안해요, 지금은 사진을 만들지 못했어요."}, ensure_ascii=False
        )

    return json.dumps({"photo_url": f"/photos/{path.name}"}, ensure_ascii=False)
