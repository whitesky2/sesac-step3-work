"""팬에게 아이돌 대화·일정·메모를 보여 줍니다."""

from datetime import datetime
from zoneinfo import ZoneInfo

import api_client
import streamlit as st


def load(path: str):
    try:
        return api_client.request("GET", path)
    except api_client.ApiError as error:
        api_client.show_error(error)
        return None


st.title("오늘은 어떤 이야기 나눌까요?")
st.caption("따뜻한 하루처럼, 편하게 말을 걸어 보세요.")

idols = load("/idols")
if not idols:
    if idols == []:
        st.info("아직 등록된 아이돌이 없습니다.")
    st.stop()

idol = st.selectbox(
    "아이돌 선택",
    idols,
    format_func=lambda item: item["name"],
    key="fan_selected_idol",
)
idol_id = idol["idol_id"]

profile, schedule_column = st.columns([1, 2])
with profile:
    detail = load(f"/idols/{idol_id}")
    if detail:
        st.image(api_client.absolute_url(detail["image_url"]), width=220)
        st.subheader(detail["name"])
        st.caption(detail["personality"])
        st.write(detail["look"])

with schedule_column:
    st.subheader("다가오는 일정")
    schedules = load(f"/schedules?idol_id={idol_id}")
    if schedules is not None:
        now = datetime.now(ZoneInfo("Asia/Seoul")).replace(tzinfo=None)
        upcoming = [
            item
            for item in schedules
            if datetime.fromisoformat(item["starts_at"]).replace(tzinfo=None) >= now
        ]
        if upcoming:
            for item in upcoming[:5]:
                starts_at = datetime.fromisoformat(item["starts_at"])
                st.write(
                    f"**{starts_at:%m월 %d일 %H:%M}** · {item['title']} · {item['kind']}"
                )
        else:
            st.caption("예정된 일정이 아직 없어요.")

st.divider()
st.subheader(f"{idol['name']}와 대화")
history = load(f"/idols/{idol_id}/messages")
if history is not None:
    for item in history:
        with st.chat_message("user"):
            st.write(item["user_message"])
        with st.chat_message("assistant", avatar=api_client.absolute_url(idol["image_url"])):
            st.write(item["idol_reply"])
            if item["photo_url"]:
                st.image(api_client.absolute_url(item["photo_url"]))

message = st.chat_input("아이돌에게 말을 걸어 보세요", key=f"chat_input_{idol_id}")
if message:
    with st.chat_message("user"):
        st.write(message)

    status = None
    try:
        with st.chat_message("assistant", avatar=api_client.absolute_url(idol["image_url"])):
            status = st.status("아이돌이 답하고 있어요", expanded=True)
            stream_state: dict[str, str | None | bool] = {
                "done": False,
                "photo_url": None,
            }

            def text_chunks():
                for event_name, data in api_client.stream_request(
                    f"/idols/{idol_id}/messages/stream",
                    body={"message": message},
                    timeout=api_client.CHAT_TIMEOUT_SECONDS,
                ):
                    if not isinstance(data, dict):
                        raise api_client.ApiError(None, "실시간 응답을 읽지 못했습니다.")
                    if event_name == "status":
                        label = data.get("message")
                        if not isinstance(label, str):
                            raise api_client.ApiError(None, "진행 안내를 읽지 못했습니다.")
                        if "사진" in label:
                            label = f"{label}. 보통 1분 정도 걸려요. 완료되면 사진을 보여 드릴게요."
                        status.update(label=label, state="running", expanded=True)
                    elif event_name == "text":
                        text = data.get("text")
                        if isinstance(text, str) and text:
                            yield text
                    elif event_name == "done":
                        photo_url = data.get("photo_url")
                        if photo_url is not None and not isinstance(photo_url, str):
                            raise api_client.ApiError(None, "사진 주소를 읽지 못했습니다.")
                        stream_state["photo_url"] = photo_url
                        stream_state["done"] = True

                if not stream_state["done"]:
                    raise api_client.ApiError(
                        None, "답이 끝나기 전에 실시간 연결이 종료되었습니다."
                    )

            st.write_stream(text_chunks())
            status.update(label="답변 완료", state="complete", expanded=False)
            photo_url = stream_state["photo_url"]
            if isinstance(photo_url, str):
                st.image(api_client.absolute_url(photo_url))
        st.rerun()
    except api_client.ApiError as error:
        if status is not None:
            status.update(label="답변을 완료하지 못했습니다", state="error", expanded=True)
        api_client.show_error(error)

with st.expander("내가 알려 준 것"):
    memories = load(f"/idols/{idol_id}/memories")
    if memories is not None:
        if not memories:
            st.caption("아직 저장된 메모가 없어요.")
        for memory in memories:
            left, right = st.columns([5, 1])
            left.write(memory["content"])
            if right.button("삭제", key=f"delete-memory-{memory['memory_id']}"):
                try:
                    api_client.request(
                        "DELETE",
                        f"/idols/{idol_id}/memories/{memory['memory_id']}",
                    )
                    st.rerun()
                except api_client.ApiError as error:
                    api_client.show_error(error)
