"""비밀번호와 Bearer 토큰의 해시 도구입니다."""

import hashlib

from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()
dummy_password_hash = password_hasher.hash("dummy-password-for-unknown-user")


def hash_password(password: str) -> str:
    """비밀번호를 Argon2id로 해시합니다."""
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """입력한 비밀번호가 저장된 해시와 일치하는지 확인합니다."""
    return password_hasher.verify(password, password_hash)


def hash_access_token(token: str) -> str:
    """무작위 Bearer 토큰을 DB에 저장할 SHA-256 해시로 바꿉니다."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
