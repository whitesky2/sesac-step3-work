"""매니저 일정 등록과 목록을 보여 줍니다."""

from datetime import datetime, timedelta

import api_client
import streamlit as st

current_user = st.session_state.get("current_user")
if not current_user or current_user.get("role") != "manager":
    st.error("매니저 계정으로 로그인해 주세요.")
    st.stop()

st.title("일정 관리")
st.caption("아이돌의 다음 만남과 방송 일정을 등록하세요.")

try:
    idols = api_client.request("GET", "/idols")
except api_client.ApiError as error:
    api_client.show_error(error)
    st.stop()

if not idols:
    st.info("등록된 아이돌이 없습니다.")
    st.stop()

with st.form("schedule_form"):
    idol = st.selectbox(
        "아이돌",
        idols,
        format_func=lambda item: item["name"],
        key="manager_selected_idol",
    )
    title = st.text_input("일정 이름", placeholder="예: 새벽 라디오 라이브")
    kind = st.text_input("일정 종류", placeholder="예: 라이브 방송")
    starts_at = st.datetime_input(
        "시작 날짜와 시각",
        value=datetime.now().replace(second=0, microsecond=0) + timedelta(days=1),
        min_value=datetime.now().replace(second=0, microsecond=0),
    )
    submitted = st.form_submit_button("일정 등록", type="primary")

if submitted:
    try:
        created = api_client.request(
            "POST",
            "/manager/schedules",
            body={
                "idol_id": idol["idol_id"],
                "title": title,
                "kind": kind,
                "starts_at": starts_at.isoformat(timespec="seconds"),
            },
        )
        st.success(f"{created['title']} 일정을 등록했어요.")
    except api_client.ApiError as error:
        api_client.show_error(error)

st.subheader("등록된 일정")
selected_idol = st.selectbox(
    "일정 목록의 아이돌",
    idols,
    format_func=lambda item: item["name"],
    key="manager_schedule_filter",
)
try:
    schedules = api_client.request(
        "GET", f"/schedules?idol_id={selected_idol['idol_id']}"
    )
except api_client.ApiError as error:
    api_client.show_error(error)
else:
    if schedules:
        for item in schedules:
            starts_at = datetime.fromisoformat(item["starts_at"])
            st.write(
                f"**{starts_at:%Y-%m-%d %H:%M}** · {item['title']} · "
                f"{item['kind']} · {item['schedule_id']}번"
            )
    else:
        st.caption("등록된 일정이 없습니다.")
