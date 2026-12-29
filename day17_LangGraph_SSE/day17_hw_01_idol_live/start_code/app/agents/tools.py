"""에이전트 계층: 챗봇의 도구 셋입니다. 데이터 접근, 공용, 같은 계층의 image_maker 만 부릅니다."""

import logging
import secrets
from dataclasses import dataclass
from typing import Any

from langchain.tools import ToolRuntime
from langchain_core.tools import tool

from app.agents import image_maker
from app.core.clock import korea_now
from app.core.config import PHOTO_DIR, PROFILE_DIR
from app.db import idol_store

logger = logging.getLogger(__name__)


@dataclass
class ChatContext:
    """지금 대화하는 팬과 아이돌, 하루에 보낼 사진 수를 담습니다. 모델이 정하지 않고 서버가 넣습니다."""

    fan_number: int
    idol: dict[str, Any]
    photo_limit: int  # 팬 한 명에게 하루에 보내는 사진 수


# ToolRuntime: 도구가 실행될 때 서버가 넣어 주는 정보입니다. 모델에 전달되는 도구 스키마에는 나오지 않습니다
@tool
def find_schedules(runtime: ToolRuntime[ChatContext]) -> str:
    """지금 대화하는 아이돌의 다가오는 일정을 찾습니다. 방송, 팬미팅, 신곡 일정을 물을 때 씁니다."""
    schedules = [s for s in idol_store.find_schedules(runtime.context.idol["idol_number"], None) if s["starts_at"] >= korea_now()]
    return "\n".join(f"{s['starts_at'].replace('T', ' ')} {s['kind']}: {s['title']}" for s in schedules) or "다가오는 일정이 없습니다."


@tool
def save_memo(content: str, runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 자기 이야기(목표, 근황, 앞둔 일, 좋아하는 것)를 하면 답하기 전에 부릅니다. 다음 대화에서 기억하도록 한 문장으로 저장합니다. 연락처, 주소, 비밀번호는 저장하지 않습니다."""
    idol_store.add_memo(runtime.context.fan_number, runtime.context.idol["idol_number"], content)
    return "기억했습니다."


# content_and_artifact: 앞의 값은 모델이 읽을 글이고, 뒤의 값은 모델에 보내지 않고 서비스가 꺼내 쓰는 값입니다
@tool(response_format="content_and_artifact")
def send_photo(scene: str, runtime: ToolRuntime[ChatContext]) -> tuple[str, str | None]:
    """팬이 사진이나 그림을 보내 달라고 할 때, 내 모습을 그린 사진을 한 장 만들어 보냅니다. scene 에는 장소, 하는 일, 옷차림, 표정을 한 문장으로 적습니다. 노출이 있거나 폭력적인 장면, 실존 인물이 나오는 장면에는 쓰지 않습니다."""
    idol, fan_number, today = runtime.context.idol, runtime.context.fan_number, korea_now()[:10]
    file_name = f"{secrets.token_urlsafe(12)}.png"  # 다른 팬이 짐작하기 어려운 이름
    if not idol_store.add_photo(fan_number, idol["idol_number"], file_name, today, runtime.context.photo_limit):  # 그리기 전에 한 장을 먼저 잡아 둡니다
        return "오늘 보낼 수 있는 사진을 모두 보냈습니다. 내일 다시 보낼 수 있다고 답합니다.", None
    profile = PROFILE_DIR / idol["image"]
    try:
        image_maker.make_image(f"{idol['look']}. {scene[:200]}", PHOTO_DIR / file_name, profile if profile.exists() else None)
    except (image_maker.ImageError, OSError, ValueError) as error:  # OSError: 실행이나 저장 실패, ValueError: 출력이 JSON 이 아님
        logger.warning("사진을 만들지 못했습니다: %r", error)
        idol_store.delete_photo(file_name)
        return f"사진을 만들지 못했습니다: {error} 팬에게 사과하고 나중에 다시 부탁해 달라고 답합니다.", None
    return "사진을 보냈습니다. 사진에 어울리는 말을 한두 문장 덧붙입니다.", f"/photos/{file_name}"
