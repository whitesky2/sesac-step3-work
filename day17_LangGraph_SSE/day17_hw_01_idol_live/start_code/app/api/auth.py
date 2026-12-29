"""API 계층: 회원 가입, 로그인, 내 정보 엔드포인트입니다."""

from typing import Any

from fastapi import APIRouter, HTTPException

from app.api.deps import UserDep
from app.api.schemas import LoginRequest, LoginResponse, SignupRequest, User
from app.services import auth_service

router = APIRouter(tags=["로그인"])


@router.post("/signup", response_model=User)
def signup(request: SignupRequest) -> dict[str, str]:
    """팬으로 가입합니다. 이미 있는 아이디는 409 입니다."""
    user = auth_service.signup(request.login_id, request.password, request.nickname)
    if user is None:
        raise HTTPException(status_code=409, detail="이미 있는 아이디입니다.")
    return user


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest) -> dict[str, str]:
    """아이디와 비밀번호를 확인하고 토큰을 발급합니다. 틀리면 401 입니다."""
    token = auth_service.login(request.login_id, request.password)
    if token is None:  # 아이디와 비밀번호 가운데 어느 것이 틀렸는지는 알려 주지 않습니다
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 틀립니다.")
    return {"token": token}


@router.get("/me", response_model=User)
def read_me(user: UserDep) -> dict[str, Any]:
    """로그인한 회원의 닉네임과 역할을 돌려줍니다."""
    return user
