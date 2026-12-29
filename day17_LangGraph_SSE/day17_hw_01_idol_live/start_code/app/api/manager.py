"""API 계층: 매니저가 쓰는 엔드포인트입니다. 모든 요청에서 매니저 역할을 확인합니다."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import require_manager
from app.api.schemas import Schedule, ScheduleRequest
from app.services import idol_service

router = APIRouter(prefix="/manager", tags=["매니저"], dependencies=[Depends(require_manager)])


@router.post("/schedules", response_model=Schedule)
def create_schedule(request: ScheduleRequest) -> dict[str, Any]:
    """일정을 등록합니다. 같은 시각에 일정이 있으면 409 입니다."""
    if idol_service.get_idol(request.idol_number) is None:
        raise HTTPException(status_code=404, detail=f"{request.idol_number}번 아이돌을 찾을 수 없습니다.")
    schedule = idol_service.add_schedule(request.idol_number, request.title, request.kind, request.starts_at.strftime("%Y-%m-%dT%H:%M"))
    if schedule is None:
        raise HTTPException(status_code=409, detail="같은 시각에 이미 일정이 있습니다.")
    return schedule
