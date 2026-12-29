"""API 계층: 아이돌과 일정을 보여 주는 엔드포인트입니다."""

from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query

from app.api.schemas import Idol, Schedule
from app.services import idol_service

router = APIRouter(tags=["아이돌"])


@router.get("/idols", response_model=list[Idol])
def read_idols() -> list[dict[str, Any]]:
    """아이돌 목록을 돌려줍니다."""
    return idol_service.find_idols()


@router.get("/idols/{idol_number}", response_model=Idol)
def read_idol(idol_number: int) -> dict[str, Any]:
    """아이돌 하나를 돌려줍니다. 없는 번호는 404 입니다."""
    idol = idol_service.get_idol(idol_number)
    if idol is None:
        raise HTTPException(status_code=404, detail=f"{idol_number}번 아이돌을 찾을 수 없습니다.")
    return idol


@router.get("/schedules", response_model=list[Schedule])
def read_schedules(idol_number: int | None = None, month: Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")] = None) -> list[dict[str, Any]]:
    """아이돌과 달로 일정을 찾습니다."""
    return idol_service.find_schedules(idol_number, month)
