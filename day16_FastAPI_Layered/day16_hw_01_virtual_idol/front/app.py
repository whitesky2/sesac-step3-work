"""버추얼 아이돌 팬·매니저 Streamlit 앱입니다."""

import streamlit as st

st.set_page_config(page_title="버추얼 아이돌", page_icon="🌙", layout="wide")

st.session_state.setdefault("access_token", None)
st.session_state.setdefault("current_user", None)

current_user = st.session_state.current_user
login_page = st.Page("login.py", title="로그인·가입", icon=":material/login:")
fan_page = st.Page("fan.py", title="팬 페이지", icon=":material/chat:")
manager_page = st.Page("manager.py", title="매니저 페이지", icon=":material/event:")

if current_user is None:
    page = st.navigation([login_page], position="hidden")
else:
    st.sidebar.markdown(f"**{current_user['nickname']}** · {current_user['role']}")
    if st.sidebar.button("로그아웃", use_container_width=True):
        st.session_state.pop("access_token", None)
        st.session_state.pop("current_user", None)
        st.rerun()
    pages = {"팬": [fan_page]}
    if current_user["role"] == "manager":
        pages["관리"] = [manager_page]
    page = st.navigation(pages)

page.run()
