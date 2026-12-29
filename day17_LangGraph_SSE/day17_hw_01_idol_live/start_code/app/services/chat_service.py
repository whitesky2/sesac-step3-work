"""서비스 계층: 프로필, 메모, 지난 대화를 모아 에이전트에 보내고, 답을 저장하는 순서입니다."""

import logging
from typing import Any

from app.agents.idol_agent import Agent, ChatContext
from app.agents.prompts import build_prompt
from app.core.clock import korea_now
from app.db import idol_store

logger = logging.getLogger(__name__)
HISTORY_LIMIT = 10  # 에이전트에 보내는 지난 메시지 수


def answer(agent: Agent, fan: dict[str, Any], idol_number: int, message: str, photo_limit: int) -> dict[str, Any]:
    """아이돌의 답과, 사진을 보냈으면 사진의 주소를 돌려줍니다. 아이돌이 있는지는 API 계층의 의존성이 먼저 확인합니다."""
    idol = idol_store.get_idol(idol_number)
    if idol is None:
        raise ValueError(f"{idol_number}번 아이돌이 없습니다.")
    fan_number, asked_at = fan["user_number"], korea_now()
    prompt = build_prompt(idol, fan["nickname"], idol_store.find_memos(fan_number, idol_number), asked_at)
    history = [{"role": m["role"], "content": m["content"]} for m in idol_store.find_messages(fan_number, idol_number, HISTORY_LIMIT)]  # 모델에는 말만 보냅니다
    messages = [{"role": "system", "content": prompt}, *history, {"role": "user", "content": message}]
    result = agent.invoke({"messages": messages}, context=ChatContext(fan_number=fan_number, idol=idol, photo_limit=photo_limit))["messages"]
    tool_results = [m for m in result if m.type == "tool"]
    logger.info("에이전트가 부른 도구 순서: %s", " -> ".join(str(m.name) for m in tool_results) or "없음")
    image_url = next((m.artifact for m in reversed(tool_results) if m.name == "send_photo" and m.artifact), None)  # 도구가 만든 사진의 주소
    reply = str(result[-1].text)
    idol_store.add_messages(fan_number, idol_number, message, asked_at, reply, image_url, korea_now())
    return {"answer": reply, "image_url": image_url}
