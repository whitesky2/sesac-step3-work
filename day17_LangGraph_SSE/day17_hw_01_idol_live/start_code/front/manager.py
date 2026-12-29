"""매니저 페이지입니다. front/app.py 가 매니저에게만 메뉴에 더합니다. app/ 을 import 하지 않고 API 에 요청합니다."""

from datetime import date, datetime, time

import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.title("🗓️ 일정 관리")
headers = {"Authorization": f"Bearer {st.session_state.token}"}

names = {idol["idol_number"]: idol["name"] for idol in httpx.get(f"{API_URL}/idols").raise_for_status().json()}

with st.form("schedule", clear_on_submit=True):
    idol_number = st.selectbox("아이돌", names, format_func=names.get)
    title = st.text_input("제목")
    kind = st.selectbox("종류", ["라이브 방송", "팬미팅", "신곡 공개"])
    day = st.date_input("날짜", date.today())
    clock = st.time_input("시각", time(20, 0))
    if st.form_submit_button("등록", type="primary"):
        body = {"idol_number": idol_number, "title": title, "kind": kind, "starts_at": datetime.combine(day, clock).isoformat()}
        response = httpx.post(f"{API_URL}/manager/schedules", json=body, headers=headers)
        if response.status_code == 200:
            st.success("등록했습니다.")
        else:  # 401 만료, 409 같은 시각, 422 빈 제목
            st.error(f"{response.status_code}: {response.json()['detail']}")

schedules = httpx.get(f"{API_URL}/schedules").raise_for_status().json()
st.dataframe([{"시각": s["starts_at"].replace("T", " "), "아이돌": names[s["idol_number"]], "종류": s["kind"], "제목": s["title"]} for s in schedules], hide_index=True)
