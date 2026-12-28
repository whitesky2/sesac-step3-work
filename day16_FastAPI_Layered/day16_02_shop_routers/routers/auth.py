"""로그인 APIRouter 입니다. 아이디와 비밀번호를 확인해 토큰을 발급하고, 로그인한 회원의 정보를 보여 줍니다."""

import hashlib
import secrets

from fastapi import APIRouter, HTTPException

from deps import ShopConnectionDep, UserDep
from schemas import LoginRequest, LoginResponse, User

# 주소가 /login 과 /me 로 서로 달라 prefix 를 쓰지 않습니다
router = APIRouter(tags=["로그인"])


# ---------- 설명: 비밀번호 해시 ----------
# 해시: 원래 값으로 되돌릴 수 없게 바꾼 값입니다. DB 에는 비밀번호 대신 해시를 저장합니다
# salt: 해시를 만들 때 섞는 무작위 값입니다. 비밀번호가 같은 회원끼리도 해시가 달라집니다

# ---------- 예시 1: 비밀번호 확인 ----------
def verify_password(password: str, saved: str) -> bool:
    """입력한 비밀번호를 저장할 때와 같은 salt 로 해시해, DB 에 저장된 해시와 비교합니다."""
    salt, password_hash = saved.split("$")
    entered = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1).hex()
    return secrets.compare_digest(entered, password_hash)


# ---------- 예시 2: 로그인하고 토큰 받기 ----------
# 요청 예: POST /login, 본문 {"login_id": "hong", "password": "hong1234"}
# 응답 예: {"token": "무작위 글자 43자"}  비밀번호가 틀리면 401
@router.post("/login")
def login(request: LoginRequest, connection: ShopConnectionDep) -> LoginResponse:
    """아이디와 비밀번호가 맞으면 토큰을 만들어 저장하고 돌려줍니다."""
    user = connection.execute("SELECT * FROM users WHERE login_id = ?", (request.login_id,)).fetchone()
    if user is None or not verify_password(request.password, user["password_hash"]):
        # 아이디와 비밀번호 가운데 어느 것이 틀렸는지는 알려 주지 않습니다
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 틀립니다.")

    token = secrets.token_urlsafe(32)  # 남이 짐작할 수 없는 무작위 글자 43자
    connection.execute("INSERT INTO sessions (token, user_number) VALUES (?, ?)", (token, user["user_number"]))
    connection.commit()
    return LoginResponse(token=token)


# ---------- 예시 3: 내 정보 ----------
# 요청 예: GET /me, 헤더 Authorization: Bearer 로그인할 때 받은 토큰
# 응답 예: {"login_id": "hong", "name": "홍길동", "role": "customer"}  토큰이 없거나 틀리면 401
@router.get("/me")
def read_me(user: UserDep) -> User:
    """로그인한 회원의 정보를 돌려줍니다."""
    return User.model_validate(user)
