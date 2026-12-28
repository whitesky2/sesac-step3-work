"""API 키 APIRouter 입니다. /api-keys 로 시작하는 주소를 맡습니다."""

import secrets

from fastapi import APIRouter

from deps import KeyOwnerDep, ShopConnectionDep, UserDep, hash_api_key
from schemas import IssuedKey, User

router = APIRouter(prefix="/api-keys", tags=["API 키"])


# ---------- 예시 1: 로그인한 회원에게 API 키 발급하기 ----------
# 요청 예: POST /api-keys, 헤더 Authorization: Bearer 로그인할 때 받은 토큰
# 응답 예: {"api_key": "무작위 글자 32자"}  로그인하지 않았으면 401
@router.post("")
def issue_api_key(user: UserDep, connection: ShopConnectionDep) -> IssuedKey:
    """API 키를 만들어 돌려줍니다. 다시 발급하면 앞의 키는 쓸 수 없습니다."""
    api_key = secrets.token_urlsafe(24)  # 남이 짐작할 수 없는 무작위 글자 32자
    # INSERT OR REPLACE: 이 회원의 키가 이미 있으면 새 키로 바꿉니다
    connection.execute(
        "INSERT OR REPLACE INTO api_keys (user_number, key_hash) VALUES (?, ?)",
        (user["user_number"], hash_api_key(api_key)),
    )
    connection.commit()
    return IssuedKey(api_key=api_key)  # DB 에는 해시만 남으므로, 키는 이 응답에서 한 번만 볼 수 있습니다


# ---------- 예시 2: API 키의 주인 보기 ----------
# 요청 예: GET /api-keys/me, 헤더 X-API-Key: 발급받은 키
# 응답 예: {"login_id": "hong", "name": "홍길동", "role": "customer"}  키가 없거나 틀리면 401
@router.get("/me")
def read_key_owner(owner: KeyOwnerDep) -> User:
    """API 키를 발급받은 회원의 정보를 돌려줍니다."""
    return User.model_validate(owner)
