"""4단계: 03_sse.py 서버가 보내는 이벤트를 Streamlit 화면에 보여 줍니다. 완성된 코드입니다.

배우는 것: 진행 상황을 상자에 쌓는 방법, 받은 글을 이어 붙이는 방법, 중간에 끊긴 답을 알리는 방법
직접 하기: 여기서 본 방법으로 실습 02 의 화면 만들기(실습 02 의 TODO 3)

실행: 03_sse 서버를 켜 둔 채, 다른 터미널에서 uv run streamlit run 04_screen.py
"""

import json
import time
from collections.abc import Iterator
from typing import Any

import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"  # 03_sse 서버의 주소입니다

st.title("온라인 서점")


# ---------- 설명: 화면에서 SSE 받기 ----------
# httpx.stream: 응답이 끝나기를 기다리지 않고, 받은 줄부터 차례로 읽게 합니다
# st.empty: 나중에 내용을 바꿀 수 있는 자리입니다. 같은 자리에 다시 쓰면 앞의 내용이 새 내용으로 바뀝니다

# ---------- 예시 1: SSE 의 줄을 이벤트로 바꾸기 ----------
# 받은 줄: event: status  /  data: {"text": "배송 상태를 확인하고 있습니다"}
# 돌려주는 값: ("status", {"text": "배송 상태를 확인하고 있습니다"})
def read_events(response: httpx.Response) -> Iterator[tuple[str, dict[str, Any]]]:
    """event 줄과 data 줄을 읽어 (이벤트 이름, 내용) 을 차례로 돌려줍니다."""
    name = ""
    for line in response.iter_lines():
        if line.startswith("event: "):
            name = line.removeprefix("event: ")
        if line.startswith("data: "):
            yield name, json.loads(line.removeprefix("data: "))


# ---------- 예시 2: 안내를 보여 주고 결과로 바꾸기 ----------
def show_delivery(order_number: int) -> None:
    """status 이벤트의 안내를 보여 주고, done 이벤트가 오면 같은 자리를 배송 상태로 바꿉니다."""
    box = st.empty()
    with httpx.stream("GET", f"{API_URL}/orders/{order_number}/delivery/stream", timeout=60) as response:
        if response.status_code != 200:  # 없는 주문이면 이벤트 대신 404 를 받습니다
            box.error(f"{order_number}번 주문을 조회하지 못했습니다. (상태 코드 {response.status_code})")
            return
        for name, data in read_events(response):
            if name == "status":
                box.info(data["text"])
            elif name == "done":
                box.success(f"{data['title']}: {data['status']}, 도착 날짜 {data['arrival_date']}")


st.subheader("배송 조회")
order_number = st.number_input("주문 번호", min_value=1, value=501)
if st.button("조회하기"):
    show_delivery(order_number)


# ---------- 예시 3: 그래프의 진행 상황 쌓아 보여 주기 ----------
# st.status: 지금 하는 일을 차례로 쌓아 보여 주는 상자입니다. update 로 제목과 상태를 바꿉니다
def show_chat(question: str) -> None:
    """노드가 끝날 때마다 온 안내를 상자에 쌓고, 답이 오면 상자 아래에 보여 줍니다."""
    box = st.status("답을 준비하고 있습니다", expanded=True)
    with httpx.stream("GET", f"{API_URL}/chat/stream", params={"question": question}, timeout=60) as response:
        if response.status_code != 200:
            box.update(label=f"답을 받지 못했습니다. (상태 코드 {response.status_code})", state="error")
            return
        for name, data in read_events(response):
            if name == "status":
                box.write(data["text"])
            elif name == "done":
                box.update(label="답이 도착했습니다", state="complete", expanded=True)
                st.write(data["answer"])


st.subheader("상담")
question = st.text_input("질문", "주문한 책 언제 와요?")
if st.button("물어보기"):
    show_chat(question)


# ---------- 예시 4: 받은 글을 이어 붙이기 ----------
def show_intro(book_number: int) -> None:
    """token 이벤트의 글을 앞의 글 뒤에 붙여, 지금까지 받은 글을 같은 자리에 다시 보여 줍니다."""
    time_box, answer_box = st.empty(), st.empty()
    answer, start = "", time.perf_counter()
    with httpx.stream("GET", f"{API_URL}/books/{book_number}/intro/stream", timeout=60) as response:
        if response.status_code != 200:
            answer_box.error(f"책 소개를 받지 못했습니다. (상태 코드 {response.status_code})")
            return
        for name, data in read_events(response):
            if name == "token":
                if not answer:
                    time_box.caption(f"첫 글 {time.perf_counter() - start:.1f}초")
                answer += data["text"]
                answer_box.write(answer)


def show_whole_intro(book_number: int) -> None:
    """답을 모두 받은 뒤 한 번에 보여 줍니다."""
    start = time.perf_counter()
    with st.spinner("답을 기다리고 있습니다"):
        response = httpx.get(f"{API_URL}/books/{book_number}/intro", timeout=60)
    if response.status_code != 200:
        st.error(f"책 소개를 받지 못했습니다. (상태 코드 {response.status_code})")
        return
    st.caption(f"첫 글 {time.perf_counter() - start:.1f}초")
    st.write(response.json()["text"])


st.subheader("책 소개")
whole, live = st.columns(2)
with whole:
    if st.button("한 번에 받기"):
        show_whole_intro(12)
with live:
    if st.button("실시간으로 받기"):
        show_intro(12)


# ---------- 예시 5: 중간에 끊긴 답 알리기 ----------
def show_broken() -> None:
    """error 이벤트가 오면 안내를 보여 줍니다. done 도 error 도 없이 끝나면 답이 끝났는지 알 수 없습니다."""
    answer_box, status_box = st.empty(), st.empty()
    answer, name = "", ""
    with httpx.stream("GET", f"{API_URL}/broken/stream", timeout=60) as response:
        for name, data in read_events(response):
            if name == "token":
                answer += data["text"]
                answer_box.write(answer)
            elif name == "error":
                status_box.error(data["text"])
    if name not in ("done", "error"):  # 끝을 알리는 이벤트를 받지 못했습니다
        status_box.warning("서버가 끝을 알리지 않았습니다. 화면은 답이 끝난 것인지 알 수 없습니다.")


st.subheader("오류가 나는 답")
if st.button("받아 보기"):
    show_broken()
