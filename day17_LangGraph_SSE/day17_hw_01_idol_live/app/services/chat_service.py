"""아이돌 대화의 에이전트 호출과 기록 저장을 담당합니다."""

import json
import sqlite3
from collections.abc import AsyncIterator
from datetime import datetime
from zoneinfo import ZoneInfo

from langchain_core.messages import AIMessage, AIMessageChunk, ToolMessage

from app.agents.registry import AgentRegistry
from app.agents.tools import AgentContext
from app.db import conversation_store, memory_store

_DISALLOWED_REPLY_TERMS = (
    "씨발",
    "시발",
    "개새끼",
    "병신",
    "좆같",
    "닥쳐",
    "꺼져",
    "멍청이",
    "한심하",
    "꼴좋",
)


def _reply_text(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(
            str(block.get("text", ""))
            for block in value
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return str(value)


def _extract_photo(messages: list[object]) -> str | None:
    for message in messages:
        if not isinstance(message, ToolMessage) or message.name != "send_photo":
            continue
        try:
            result = json.loads(str(message.content))
        except json.JSONDecodeError:
            continue
        if isinstance(result, dict) and isinstance(result.get("photo_url"), str):
            return result["photo_url"]
    return None


def chat(
    connection: sqlite3.Connection,
    registry: AgentRegistry,
    user_id: int,
    idol_id: int,
    message: str,
) -> dict[str, int | str | None]:
    idol_agent = registry.agents[idol_id]
    previous = conversation_store.find_recent(connection, user_id, idol_id)
    messages: list[dict[str, str]] = []
    for row in previous:
        messages.extend(
            [
                {"role": "user", "content": row["user_message"]},
                {"role": "assistant", "content": row["idol_reply"]},
            ]
        )
    saved_memories = memory_store.find_memories(connection, user_id, idol_id)
    if saved_memories:
        notes = "\n".join(f"- {row['content']}" for row in saved_memories[-20:])
        messages.append(
            {
                "role": "assistant",
                "content": f"이전에 팬이 알려준 참고 메모입니다.\n{notes}",
            }
        )
    messages.append({"role": "user", "content": message})

    response = idol_agent.graph.invoke(
        {"messages": messages},
        context=AgentContext(
            user_id=user_id,
            idol_id=idol_id,
            profile_image=idol_agent.profile_image,
            codex_timeout_seconds=registry.codex_timeout_seconds,
        ),
    )
    result_messages = response["messages"]
    reply = _reply_text(result_messages[-1].content)
    if any(term in reply.casefold() for term in _DISALLOWED_REPLY_TERMS):
        reply = "그런 말은 하지 않을게요. 서로 편안하게 이야기해요."
    photo_url = _extract_photo(result_messages)
    created_at = datetime.now(ZoneInfo("Asia/Seoul")).replace(tzinfo=None).isoformat(
        timespec="seconds"
    )
    return conversation_store.save_turn(
        connection, user_id, idol_id, message, reply, photo_url, created_at
    )


async def stream_chat(
    connection: sqlite3.Connection,
    registry: AgentRegistry,
    user_id: int,
    idol_id: int,
    message: str,
) -> AsyncIterator[tuple[str, dict[str, str | None]]]:
    """에이전트 답을 이벤트로 내보내고 완료된 대화를 저장합니다."""
    idol_agent = registry.agents[idol_id]
    previous = conversation_store.find_recent(connection, user_id, idol_id)
    messages: list[dict[str, str]] = []
    for row in previous:
        messages.extend(
            [
                {"role": "user", "content": row["user_message"]},
                {"role": "assistant", "content": row["idol_reply"]},
            ]
        )
    saved_memories = memory_store.find_memories(connection, user_id, idol_id)
    if saved_memories:
        notes = "\n".join(f"- {row['content']}" for row in saved_memories[-20:])
        messages.append(
            {
                "role": "assistant",
                "content": f"이전에 팬이 알려준 참고 메모입니다.\n{notes}",
            }
        )
    messages.append({"role": "user", "content": message})

    tool_status = {
        "find_next_schedule": "일정을 찾고 있습니다",
        "remember_fan": "팬이 알려 준 내용을 기억하고 있습니다",
        "send_photo": "사진을 그리고 있습니다",
    }
    seen_tool_calls: set[str] = set()
    tool_messages: list[ToolMessage] = []
    streamed_text = ""
    pending_text = ""
    complete_text = ""
    blocked_reply = False
    overlap = max(map(len, _DISALLOWED_REPLY_TERMS)) - 1

    async for part in idol_agent.graph.astream(
        {"messages": messages},
        context=AgentContext(
            user_id=user_id,
            idol_id=idol_id,
            profile_image=idol_agent.profile_image,
            codex_timeout_seconds=registry.codex_timeout_seconds,
        ),
        stream_mode=["messages", "updates"],
        version="v2",
    ):
        if part["type"] == "updates":
            for update in part["data"].values():
                if not isinstance(update, dict):
                    continue
                for item in update.get("messages", []):
                    if isinstance(item, AIMessage):
                        for tool_call in item.tool_calls:
                            name = tool_call.get("name")
                            call_id = tool_call.get("id") or f"{name}:{len(seen_tool_calls)}"
                            if name in tool_status and call_id not in seen_tool_calls:
                                seen_tool_calls.add(call_id)
                                yield "status", {"message": tool_status[name]}
                    elif isinstance(item, ToolMessage):
                        tool_messages.append(item)

        elif part["type"] == "messages":
            chunk, _metadata = part["data"]
            if not isinstance(chunk, AIMessageChunk):
                continue
            if chunk.tool_call_chunks or chunk.tool_calls:
                continue
            text = _reply_text(chunk.content)
            if not text or blocked_reply:
                continue
            complete_text += text
            if any(term in complete_text.casefold() for term in _DISALLOWED_REPLY_TERMS):
                blocked_reply = True
                pending_text = ""
                continue
            pending_text += text
            safe_length = len(pending_text) - overlap
            if safe_length > 0:
                safe_text = pending_text[:safe_length]
                pending_text = pending_text[safe_length:]
                streamed_text += safe_text
                yield "text", {"text": safe_text}

    if blocked_reply:
        safe_reply = "그런 말은 하지 않을게요. 서로 편안하게 이야기해요."
        streamed_text += safe_reply
        yield "text", {"text": safe_reply}
    elif pending_text:
        streamed_text += pending_text
        yield "text", {"text": pending_text}

    photo_url = _extract_photo(tool_messages)
    created_at = datetime.now(ZoneInfo("Asia/Seoul")).replace(tzinfo=None).isoformat(
        timespec="seconds"
    )
    conversation_store.save_turn(
        connection, user_id, idol_id, message, streamed_text, photo_url, created_at
    )
    yield "done", {"photo_url": photo_url}


def read_history(
    connection: sqlite3.Connection, user_id: int, idol_id: int
) -> list[dict[str, int | str | None]]:
    return [dict(row) for row in conversation_store.find_all(connection, user_id, idol_id)]
