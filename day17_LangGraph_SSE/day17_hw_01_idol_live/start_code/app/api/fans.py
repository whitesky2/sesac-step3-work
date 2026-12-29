"""API 계층: 팬의 지난 대화와 메모 엔드포인트입니다."""

from typing import Any

from fastapi import APIRouter, HTTPException

from app.api.deps import UserDep
from app.api.schemas import Memo, Message
from app.services import fan_service, idol_service

router = APIRouter(tags=["팬"])


@router.get("/me/messages", response_model=list[Message])
def read_messages(idol_number: int, user: UserDep) -> list[dict[str, Any]]:
    """고른 아이돌과 나눈 대화와 받은 사진을 돌려줍니다. 없는 아이돌은 404 입니다."""
    if idol_service.get_idol(idol_number) is None:
        raise HTTPException(status_code=404, detail=f"{idol_number}번 아이돌을 찾을 수 없습니다.")
    return fan_service.find_messages(user["user_number"], idol_number)


@router.get("/me/memos", response_model=list[Memo])
def read_memos(user: UserDep) -> list[dict[str, Any]]:
    """아이돌이 나에 대해 기억하는 것을 돌려줍니다."""
    return fan_service.find_memos(user["user_number"])


@router.delete("/me/memos/{memo_number}")
def delete_memo(memo_number: int, user: UserDep) -> dict[str, int]:
    """내 메모를 지웁니다. 다른 팬의 메모이거나 없는 번호면 404 입니다."""
    if not fan_service.delete_memo(user["user_number"], memo_number):
        raise HTTPException(status_code=404, detail=f"{memo_number}번 메모를 찾을 수 없습니다.")
    return {"memo_number": memo_number}
