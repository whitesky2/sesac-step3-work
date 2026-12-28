"""아이돌 일정 목록 API입니다."""

import re
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.api.deps import ConnectionDep
from app.api.schemas import Schedule
from app.services import schedule_service

router = APIRouter(prefix="/schedules", tags=["일정"])
MONTH_PATTERN = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


@router.get("", response_model=list[Schedule])
def read_schedules(
    connection: ConnectionDep,
    idol_id: Annotated[int | None, Query(ge=1)] = None,
    month: str | None = None,
) -> list[Schedule]:
    """아이돌 번호와 달을 선택해 일정 목록을 조회합니다."""
    if month is not None and MONTH_PATTERN.fullmatch(month) is None:
        raise HTTPException(status_code=422, detail="month는 YYYY-MM 형식이어야 합니다.")

    rows = schedule_service.read_schedules(connection, idol_id=idol_id, month=month)
    return [Schedule(**schedule) for schedule in rows]
