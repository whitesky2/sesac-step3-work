"""서비스 계층: 팬의 지난 대화를 보여 주고, 아이돌이 기억하는 메모를 보여 주고 지웁니다."""

from typing import Any

from app.db import idol_store


def find_messages(fan_number: int, idol_number: int) -> list[dict[str, Any]]:
    """고른 아이돌과 나눈 대화를 모두 오래된 것부터 돌려줍니다."""
    return idol_store.find_messages(fan_number, idol_number, -1)


def find_memos(fan_number: int) -> list[dict[str, Any]]:
    """아이돌들이 이 팬에 대해 기억하는 것을 돌려줍니다."""
    return idol_store.find_memos(fan_number)


def delete_memo(fan_number: int, memo_number: int) -> bool:
    """이 팬의 메모를 지웁니다."""
    return idol_store.delete_memo(fan_number, memo_number)
