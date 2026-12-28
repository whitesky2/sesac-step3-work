"""회원 가입, 로그인, 내 정보 API입니다."""

from fastapi import APIRouter, HTTPException, status

from app.api.deps import ConnectionDep, CurrentUserDep
from app.api.schemas import (
    LoginRequest,
    SignupRequest,
    SignupResponse,
    TokenResponse,
    UserMe,
)
from app.services import auth_service

router = APIRouter(tags=["인증·회원"])


@router.post(
    "/auth/signup", response_model=SignupResponse, status_code=status.HTTP_201_CREATED
)
def signup(request: SignupRequest, connection: ConnectionDep) -> SignupResponse:
    """아이디, 비밀번호, 닉네임으로 팬 계정을 만듭니다."""
    if (
        not request.username.strip()
        or not request.password.strip()
        or not request.nickname.strip()
    ):
        raise HTTPException(status_code=422, detail="아이디, 비밀번호, 닉네임은 비울 수 없습니다.")

    user = auth_service.register_fan(
        connection,
        username=request.username.strip(),
        password=request.password,
        nickname=request.nickname.strip(),
    )
    if user is None:
        raise HTTPException(status_code=409, detail="이미 사용 중인 아이디입니다.")
    return SignupResponse(**user)


@router.post("/auth/login", response_model=TokenResponse)
def login(request: LoginRequest, connection: ConnectionDep) -> TokenResponse:
    """아이디와 비밀번호를 확인하고 Bearer 토큰을 발급합니다."""
    result = auth_service.login(connection, request.username, request.password)
    if result is None:
        raise HTTPException(
            status_code=401,
            detail="아이디 또는 비밀번호가 틀렸습니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(
        access_token=result["access_token"],
        token_type=result["token_type"],
    )


@router.get("/users/me", response_model=UserMe)
def read_me(current_user: CurrentUserDep) -> UserMe:
    """로그인한 회원의 닉네임과 역할을 돌려줍니다."""
    return UserMe(
        user_id=current_user.user_id,
        nickname=current_user.nickname,
        role=current_user.role,
    )
