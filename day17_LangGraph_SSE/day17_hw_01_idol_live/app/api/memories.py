"""로그인한 회원의 아이돌별 메모 API입니다."""

from fastapi import APIRouter, HTTPException, Response, status

from app.api.deps import ConnectionDep, CurrentUserDep
from app.api.schemas import Memory
from app.services import memory_service

router = APIRouter(tags=["대화·메모"])


@router.get("/idols/{idol_id}/memories", response_model=list[Memory])
def read_memories(
    idol_id: int,
    connection: ConnectionDep,
    current_user: CurrentUserDep,
) -> list[Memory]:
    """로그인한 회원과 아이돌 사이의 메모만 조회합니다."""
    rows = memory_service.read_memories(connection, current_user.user_id, idol_id)
    return [Memory(**row) for row in rows]


@router.delete(
    "/idols/{idol_id}/memories/{memory_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_memory(
    idol_id: int,
    memory_id: int,
    connection: ConnectionDep,
    current_user: CurrentUserDep,
) -> Response:
    """로그인한 회원 소유 메모만 지웁니다."""
    deleted = memory_service.delete_memory(
        connection, memory_id, current_user.user_id, idol_id
    )
    if not deleted:
        raise HTTPException(status_code=404, detail="메모를 찾을 수 없습니다.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
