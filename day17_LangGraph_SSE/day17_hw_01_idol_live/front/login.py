"""회원 가입과 로그인을 보여 줍니다."""

import api_client
import streamlit as st

st.title("버추얼 아이돌")
st.caption("아이돌과 이야기하고, 일정을 확인해 보세요.")

login_tab, signup_tab = st.tabs(["로그인", "회원 가입"])

with login_tab:
    with st.form("login_form"):
        username = st.text_input("아이디", key="login_username")
        password = st.text_input("비밀번호", type="password", key="login_password")
        submitted = st.form_submit_button("로그인", type="primary")
    if submitted:
        try:
            login_result = api_client.request(
                "POST",
                "/auth/login",
                body={"username": username, "password": password},
            )
            user = api_client.request(
                "GET", "/users/me", token=login_result["access_token"]
            )
            st.session_state.access_token = login_result["access_token"]
            st.session_state.current_user = user
            st.rerun()
        except api_client.ApiError as error:
            if error.status_code == 401:
                st.error("아이디나 비밀번호를 확인해 주세요.")
            else:
                api_client.show_error(error)

with signup_tab:
    with st.form("signup_form"):
        new_username = st.text_input("아이디", key="signup_username")
        new_password = st.text_input(
            "비밀번호", type="password", key="signup_password"
        )
        nickname = st.text_input("닉네임", key="signup_nickname")
        signup = st.form_submit_button("가입하기")
    if signup:
        try:
            api_client.request(
                "POST",
                "/auth/signup",
                body={
                    "username": new_username,
                    "password": new_password,
                    "nickname": nickname,
                },
            )
            st.success("가입했어요. 로그인 탭에서 로그인해 주세요.")
        except api_client.ApiError as error:
            if error.status_code == 409:
                st.error("이미 사용 중인 아이디입니다.")
            else:
                api_client.show_error(error)
