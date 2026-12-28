"""아이돌·일정 API 응답 모델입니다."""

from pydantic import BaseModel


class IdolSummary(BaseModel):
    idol_id: int
    name: str
    age: int
    image_url: str


class IdolDetail(IdolSummary):
    personality: str
    speaking_style: str
    world: str
    look: str
    likes: list[str]
    catchphrase: str


class Schedule(BaseModel):
    schedule_id: int
    idol_id: int
    title: str
    kind: str
    starts_at: str
