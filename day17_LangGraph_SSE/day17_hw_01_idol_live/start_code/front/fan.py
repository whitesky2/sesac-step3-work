"""팬 페이지입니다. front/app.py 가 로그인한 사람에게 보여 줍니다. app/ 을 import 하지 않고 API 에 요청합니다."""

import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"

headers = {"Authorization": f"Bearer {st.session_state.token}"}
idols = httpx.get(f"{API_URL}/idols").raise_for_status().json()

with st.sidebar:
    idol = st.radio("대화할 아이돌", idols, format_func=lambda i: i["name"])
    if idol["image_url"]:
        st.image(API_URL + idol["image_url"])
    st.caption(f"{idol['world']}  \n좋아하는 것: {idol['likes']}")
    st.subheader("일정")
    for schedule in httpx.get(f"{API_URL}/schedules", params={"idol_number": idol["idol_number"]}).raise_for_status().json():
        st.write(f"{schedule['starts_at'][5:].replace('T', ' ')} {schedule['title']}")
    memo_box = st.container()

avatar = API_URL + idol["image_url"] if idol["image_url"] else None  # 대화 옆에 보일 프로필 사진
st.title(idol["name"])
params = {"idol_number": idol["idol_number"]}
messages = httpx.get(f"{API_URL}/me/messages", params=params, headers=headers).raise_for_status().json()  # 대화는 API 에만 저장합니다
for message in messages or [{"role": "assistant", "content": idol["catchphrase"], "image_url": None}]:  # 첫 대화 전에는 입버릇을 보여 줍니다
    with st.chat_message(message["role"], avatar=avatar if message["role"] == "assistant" else None):
        st.write(message["content"])
        if message["image_url"]:
            st.image(API_URL + message["image_url"], width=360)
if text := st.chat_input(f"{idol['name']}에게 말 걸기"):
    st.chat_message("user").write(text)
    with st.spinner(f"{idol['name']}의 답을 기다립니다. 사진은 1분쯤 걸립니다"):
        body = {"idol_number": idol["idol_number"], "message": text}
        httpx.post(f"{API_URL}/chat", json=body, headers=headers, timeout=240).raise_for_status()
    st.rerun()  # 답과 사진, 새 메모를 API 에서 다시 읽어 그립니다

with memo_box:  # 사이드바의 일정 아래에 메모를 그립니다
    st.subheader("나에 대해 기억하는 것")
    for memo in httpx.get(f"{API_URL}/me/memos", headers=headers).raise_for_status().json():
        if memo["idol_number"] == idol["idol_number"] and st.button(f"🗑️ {memo['content']}", key=f"memo-{memo['memo_number']}"):
            httpx.delete(f"{API_URL}/me/memos/{memo['memo_number']}", headers=headers).raise_for_status()
            st.rerun()
