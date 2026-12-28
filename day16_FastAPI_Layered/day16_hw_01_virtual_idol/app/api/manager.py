"""매니저 전용 일정 등록 API입니다."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import ConnectionDep, require_manager
from app.api.schemas import Schedule, ScheduleCreate
from app.services import manager_service

router = APIRouter(
    prefix="/manager",
    tags=["매니저"],
    dependencies=[Depends(require_manager)],
)


@router.post(
    "/schedules", response_model=Schedule, status_code=status.HTTP_201_CREATED
)
def create_schedule(
    request: ScheduleCreate,
    connection: ConnectionDep,
) -> Schedule:
    """매니저가 아이돌 일정을 등록합니다."""
    if not request.title.strip() or not request.kind.strip():
        raise HTTPException(status_code=422, detail="일정 제목과 종류는 비울 수 없습니다.")
    try:
        starts_at = datetime.fromisoformat(request.starts_at).isoformat(
            timespec="seconds"
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail="starts_at은 ISO 8601 날짜·시각이어야 합니다.",
        ) from error

    result, schedule = manager_service.create_schedule(
        connection,
        idol_id=request.idol_id,
        title=request.title.strip(),
        kind=request.kind.strip(),
        starts_at=starts_at,
    )
    if result == "idol_missing":
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다.")
    if result == "schedule_conflict":
        raise HTTPException(
            status_code=409,
            detail="같은 아이돌의 같은 시각에 이미 일정이 있습니다.",
        )
    if schedule is None:
        raise HTTPException(status_code=500, detail="일정을 등록하지 못했습니다.")
    return Schedule(**schedule)
