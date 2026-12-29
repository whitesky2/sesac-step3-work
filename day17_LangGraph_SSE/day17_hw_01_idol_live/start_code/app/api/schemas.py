"""API 계층의 요청 스키마와 응답 스키마입니다."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, NaiveDatetime, field_validator


class Idol(BaseModel):
    """아이돌 프로필입니다."""

    idol_number: int
    name: str
    age: int
    personality: str
    world: str
    likes: str
    catchphrase: str
    image_url: str | None  # 프로필 그림의 주소


class ScheduleRequest(BaseModel):
    """POST /manager/schedules 의 요청 본문입니다."""

    model_config = ConfigDict(str_strip_whitespace=True)
    idol_number: int
    title: str = Field(min_length=1, max_length=50)
    kind: Literal["라이브 방송", "팬미팅", "신곡 공개"]
    starts_at: NaiveDatetime  # 한국 시각. 시간대 표시나 숫자는 422 입니다

    @field_validator("starts_at", mode="before")
    @classmethod
    def require_clock(cls, value: object) -> object:
        """날짜만 적은 값은 00:00 으로 받지 않고 422 로 막습니다."""
        if ":" not in str(value):
            raise ValueError("날짜와 시각을 2027-01-10T20:00 형식으로 적습니다.")
        return value


class Schedule(BaseModel):
    """일정 하나입니다."""

    schedule_number: int
    idol_number: int
    title: str
    kind: str
    starts_at: str


class LoginRequest(BaseModel):
    """POST /login 의 요청 본문입니다."""

    model_config = ConfigDict(str_strip_whitespace=True)
    login_id: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=1, max_length=50)


class SignupRequest(LoginRequest):
    """POST /signup 의 요청 본문입니다. 역할은 요청으로 받지 않습니다."""

    nickname: str = Field(min_length=1, max_length=20)


class LoginResponse(BaseModel):
    """POST /login 의 응답 본문입니다."""

    token: str


class User(BaseModel):
    """로그인한 회원입니다. 비밀번호 해시는 응답에 담지 않습니다."""

    nickname: str
    role: Literal["fan", "manager"]


class Message(BaseModel):
    """지난 대화의 말 하나입니다."""

    role: Literal["user", "assistant"]  # user 는 팬, assistant 는 아이돌
    content: str
    image_url: str | None  # 받은 사진의 주소
    created_at: str  # 한국 시각


class Memo(BaseModel):
    """아이돌이 팬에 대해 기억하는 것입니다."""

    memo_number: int
    idol_number: int
    content: str


class ChatRequest(BaseModel):
    """POST /chat 의 요청 본문입니다. 빈 말과 공백만 있는 말은 422 로 끝납니다."""

    model_config = ConfigDict(str_strip_whitespace=True)
    idol_number: int
    message: str = Field(min_length=1, max_length=500)


class ChatResponse(BaseModel):
    """POST /chat 의 응답 본문입니다."""

    answer: str
    image_url: str | None  # 사진을 보냈으면 사진의 주소
