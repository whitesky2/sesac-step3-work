"""여러 APIRouter 가 함께 쓰는 의존성입니다. DB 연결, 로그인한 회원 확인, 관리자 확인, API 키 확인을 둡니다."""

import hashlib
import sqlite3
from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from db import open_connection


def get_shop_connection() -> Iterator[sqlite3.Connection]:
    """요청마다 DB 연결을 열고, 요청이 끝나면 닫습니다."""
    connection = open_connection()
    try:
        yield connection
    finally:
        connection.close()


# ShopConnectionDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 get_shop_connection 을 실행해 DB 연결을 넣어 줍니다
ShopConnectionDep = Annotated[sqlite3.Connection, Depends(get_shop_connection)]


# ---------- 설명: 로그인 토큰 ----------
# 토큰: 로그인하면 서버가 발급하는 긴 문자열입니다. 요청마다 비밀번호 대신 보내고, 1시간 뒤 만료됩니다
# Bearer: 토큰을 요청 헤더 "Authorization: Bearer 토큰" 에 넣어 보내는 방식입니다. HTTPBearer 가 이 헤더에서 토큰을 꺼냅니다
bearer = HTTPBearer(auto_error=False)  # 토큰이 없으면 None 을 넘겨줍니다. 401 응답은 아래 get_user 가 보냅니다


def get_user(
    connection: ShopConnectionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> dict[str, Any]:
    """토큰으로 회원을 찾습니다. 토큰이 없거나 틀리거나 만료되었으면 401 로 답합니다."""
    token = credentials.credentials if credentials else None
    user = connection.execute(
        """SELECT users.* FROM sessions JOIN users ON users.user_number = sessions.user_number
        WHERE sessions.token = ? AND sessions.created_at > datetime('now', '-1 hour')""",
        (token,),
    ).fetchone()
    if user is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")
    return user


# UserDep: 인자의 형식으로 적은 엔드포인트는 로그인한 회원만 쓸 수 있습니다
UserDep = Annotated[dict[str, Any], Depends(get_user)]


# 401: 누가 보낸 요청인지 확인할 수 없을 때의 상태 코드입니다
# 403: 누구인지는 확인했지만 그 일을 할 권한이 없을 때의 상태 코드입니다
def require_admin(user: UserDep) -> None:
    """로그인한 회원의 역할이 admin 이 아니면 403 으로 답합니다."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="관리자만 쓸 수 있습니다.")


# ---------- 설명: API 키 ----------
# API 키: 프로그램이 로그인하지 않고 요청을 보낼 때 쓰는 값입니다. 로그인한 회원이 따로 발급받고, 다시 발급할 때까지 씁니다
def hash_api_key(api_key: str) -> str:
    """API 키를 되돌릴 수 없는 값(해시)으로 바꿉니다. DB 에는 이 값만 저장합니다."""
    return hashlib.sha256(api_key.encode()).hexdigest()


def get_key_owner(connection: ShopConnectionDep, x_api_key: Annotated[str | None, Header()] = None) -> dict[str, Any]:
    """요청 헤더 X-API-Key 의 키로 회원을 찾습니다. 키가 없거나 틀리면 401 로 답합니다."""
    owner = connection.execute(
        """SELECT users.* FROM api_keys JOIN users ON users.user_number = api_keys.user_number
        WHERE api_keys.key_hash = ?""",
        (hash_api_key(x_api_key or ""),),
    ).fetchone()
    if owner is None:
        raise HTTPException(status_code=401, detail="X-API-Key 헤더의 키가 없거나 틀립니다.")
    return owner


# KeyOwnerDep: 인자의 형식으로 적은 엔드포인트는 API 키가 있어야 쓸 수 있습니다
KeyOwnerDep = Annotated[dict[str, Any], Depends(get_key_owner)]
