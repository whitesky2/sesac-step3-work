"""회원 가입, 로그인, Bearer 세션 흐름을 담당합니다."""

import secrets
import sqlite3
import time
from typing import Any

from app.core.config import ACCESS_TOKEN_TTL_SECONDS, MANAGER_PASSWORD, MANAGER_USERNAME
from app.core.security import (
    dummy_password_hash,
    hash_access_token,
    hash_password,
    verify_password,
)
from app.db import user_store
from app.db.connection import open_connection


def register_fan(
    connection: sqlite3.Connection, username: str, password: str, nickname: str
) -> dict[str, Any] | None:
    """팬을 만들고, 중복 아이디면 None을 돌려줍니다."""
    try:
        with connection:
            user_id = user_store.create_user(
                connection,
                username=username,
                password_hash=hash_password(password),
                nickname=nickname,
                role="fan",
            )
    except sqlite3.IntegrityError as error:
        if "users.username" in str(error):
            return None
        raise
    return {
        "user_id": user_id,
        "username": username,
        "nickname": nickname,
        "role": "fan",
    }


def login(
    connection: sqlite3.Connection, username: str, password: str
) -> dict[str, Any] | None:
    """아이디와 비밀번호를 확인하고 새 Bearer 세션을 발급합니다."""
    user = user_store.find_user_by_username(connection, username.strip())
    if user is None:
        verify_password(password, dummy_password_hash)
        return None
    if not verify_password(password, user["password_hash"]):
        return None

    access_token = secrets.token_urlsafe(32)
    expires_at = int(time.time()) + ACCESS_TOKEN_TTL_SECONDS
    user_store.create_session(
        connection,
        token_hash=hash_access_token(access_token),
        user_id=user["user_id"],
        expires_at=expires_at,
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user["user_id"],
        "username": user["username"],
        "nickname": user["nickname"],
        "role": user["role"],
    }


def find_user_for_token(
    connection: sqlite3.Connection, access_token: str
) -> dict[str, Any] | None:
    """유효한 토큰의 회원을 찾습니다."""
    user = user_store.find_user_by_session(
        connection, hash_access_token(access_token), int(time.time())
    )
    return dict(user) if user is not None else None


def ensure_manager_account() -> None:
    """README의 기본 매니저 계정을 없을 때만 생성합니다."""
    connection = open_connection()
    try:
        if user_store.find_user_by_username(connection, MANAGER_USERNAME) is None:
            with connection:
                user_store.create_user(
                    connection,
                    username=MANAGER_USERNAME,
                    password_hash=hash_password(MANAGER_PASSWORD),
                    nickname="매니저",
                    role="manager",
                )
    finally:
        connection.close()
