"""화면의 시작점입니다. 로그인과 메뉴를 맡고, app/ 을 import 하지 않고 API 에 요청합니다. 실행: uv run streamlit run front/app.py"""

import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"


def login() -> None:
    """로그인과 회원 가입 화면입니다."""
    st.title("🎤 버추얼 아이돌 챗봇")
    login_tab, signup_tab = st.tabs(["로그인", "회원 가입"])
    with login_tab, st.form("login"):
        login_id = st.text_input("아이디", max_chars=20)
        password = st.text_input("비밀번호", type="password", max_chars=50)
        if st.form_submit_button("로그인", type="primary"):
            response = httpx.post(f"{API_URL}/login", json={"login_id": login_id, "password": password})
            if response.status_code == 200:
                st.session_state.token = response.json()["token"]
                st.rerun()
            st.error("아이디 또는 비밀번호를 확인해 주십시오.")
    with signup_tab, st.form("signup"):
        new_id = st.text_input("새 아이디", max_chars=20)
        new_password = st.text_input("새 비밀번호", type="password", max_chars=50)
        nickname = st.text_input("닉네임", max_chars=20)
        if st.form_submit_button("가입하기"):
            response = httpx.post(f"{API_URL}/signup", json={"login_id": new_id, "password": new_password, "nickname": nickname})
            if response.status_code == 200:
                st.success("가입했습니다. 로그인 탭에서 로그인합니다.")
            elif response.status_code == 409:
                st.error("이미 있는 아이디입니다.")
            else:
                st.error("아이디, 비밀번호, 닉네임을 모두 입력해 주십시오.")


st.set_page_config(page_title="버추얼 아이돌 챗봇", page_icon="🎤")
if "token" not in st.session_state:
    st.navigation([st.Page(login, title="로그인")]).run()
    st.stop()

me = httpx.get(f"{API_URL}/me", headers={"Authorization": f"Bearer {st.session_state.token}"})
if me.status_code == 401:  # 만료됐거나 맞지 않는 토큰. 화면에 남은 상태도 함께 지웁니다
    st.session_state.clear()
    st.rerun()

pages = [st.Page("fan.py", title="팬", icon="🎤")]
if me.json()["role"] == "manager":  # 메뉴에서 숨겨도 API 가 403 으로 역할을 다시 확인합니다
    pages.append(st.Page("manager.py", title="일정 관리", icon="🗓️"))
page = st.navigation(pages)
st.sidebar.write(f"{me.json()['nickname']} 님")
st.sidebar.button("로그아웃", on_click=st.session_state.clear)  # 토큰과 화면 상태를 모두 지웁니다
page.run()
