"""아이돌 목록과 상세 프로필 API입니다."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path

from app.api.deps import ConnectionDep
from app.api.schemas import IdolDetail, IdolSummary
from app.services import idol_service

router = APIRouter(prefix="/idols", tags=["아이돌"])


@router.get("", response_model=list[IdolSummary])
def read_idols(connection: ConnectionDep) -> list[IdolSummary]:
    """등록된 아이돌 목록을 돌려줍니다."""
    return [IdolSummary(**idol) for idol in idol_service.read_idols(connection)]


@router.get("/{idol_id}", response_model=IdolDetail)
def read_idol(
    idol_id: Annotated[int, Path(ge=1)], connection: ConnectionDep
) -> IdolDetail:
    """번호로 아이돌 프로필을 찾습니다."""
    idol = idol_service.find_idol(connection, idol_id)
    if idol is None:
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다.")
    return IdolDetail(**idol)
