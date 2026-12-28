"""Streamlit 화면에서 FastAPI를 호출하는 공통 함수입니다."""

import os
from typing import Any

import httpx
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
REQUEST_TIMEOUT_SECONDS = 15.0
CHAT_TIMEOUT_SECONDS = 210.0


class ApiError(Exception):
    """HTTP API가 성공 응답을 주지 않았습니다."""

    def __init__(self, status_code: int | None, detail: Any):
        super().__init__(str(detail))
        self.status_code = status_code
        self.detail = detail


def request(
    method: str,
    path: str,
    *,
    token: str | None = None,
    body: dict[str, Any] | None = None,
    timeout: float = REQUEST_TIMEOUT_SECONDS,
) -> Any:
    """JSON 요청을 보내고, API 오류를 화면에서 다루기 쉬운 예외로 바꿉니다."""
    headers: dict[str, str] = {}
    access_token = token or st.session_state.get("access_token")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"
    try:
        response = httpx.request(
            method,
            f"{API_BASE_URL}{path}",
            headers=headers,
            json=body,
            timeout=timeout,
        )
    except httpx.RequestError as error:
        raise ApiError(None, "API 서버에 연결하지 못했습니다.") from error

    if not response.is_success:
        try:
            detail = response.json().get("detail", "요청을 처리하지 못했습니다.")
        except (ValueError, AttributeError):
            detail = "요청을 처리하지 못했습니다."
        raise ApiError(response.status_code, detail)
    if response.status_code == 204:
        return None
    return response.json()


def absolute_url(path: str) -> str:
    """API가 돌려준 상대 사진 주소를 브라우저가 읽을 주소로 바꿉니다."""
    if path.startswith(("http://", "https://")):
        return path
    return f"{API_BASE_URL}/{path.lstrip('/')}"


def show_error(error: ApiError) -> None:
    """상태 코드별로 사용자에게 필요한 오류 안내를 보여줍니다."""
    if error.status_code == 401:
        st.session_state.pop("access_token", None)
        st.session_state.pop("current_user", None)
        st.warning("로그인이 만료되었습니다. 다시 로그인해 주세요.")
        st.rerun()
    if error.status_code == 403:
        st.error("이 기능을 사용할 권한이 없습니다.")
    elif error.status_code == 404:
        st.error("요청한 항목을 찾지 못했습니다.")
    elif error.status_code == 409:
        st.error("이미 등록된 일정입니다. 시각을 확인해 주세요.")
    elif error.status_code == 422:
        st.error("입력한 값을 확인해 주세요.")
    else:
        st.error(str(error.detail))
