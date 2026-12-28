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


class SignupRequest(BaseModel):
    username: str
    password: str
    nickname: str


class LoginRequest(BaseModel):
    username: str
    password: str


class UserMe(BaseModel):
    user_id: int
    nickname: str
    role: str


class SignupResponse(BaseModel):
    user_id: int
    username: str
    nickname: str
    role: str


class AuthenticatedUser(BaseModel):
    user_id: int
    username: str
    nickname: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class Memory(BaseModel):
    memory_id: int
    content: str
    created_at: str


class ScheduleCreate(BaseModel):
    idol_id: int
    title: str
    kind: str
    starts_at: str


class MessageRequest(BaseModel):
    message: str


class ConversationMessage(BaseModel):
    message_id: int
    user_message: str
    idol_reply: str
    photo_url: str | None
    created_at: str
