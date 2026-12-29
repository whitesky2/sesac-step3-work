# 4단계 Streamlit 화면에서 SSE 받기

코드 파일: `04_screen.py`. 3단계의 `03_sse` 서버를 켜 둔 채 실행합니다.

이 단계를 마치면 서버가 보낸 이벤트를 화면에서 받는 대로 보여 주는 방법을 알고, 실습 02 의 쇼핑몰 화면에 쓸 수 있습니다.

## 01. 이벤트마다 화면이 하는 일

<img src="images/screen.gif" width="720" alt="물어보기를 누르면 질문을 확인했다는 안내와 주문을 찾았다는 안내가 차례로 쌓인 뒤 답이 나오고, 실시간으로 받기를 누르면 책 소개가 이어서 나오는 화면">

| 받은 이벤트 | 화면이 하는 일 |
|---|---|
| `status` | 그래프가 지금 하는 일을 보여 주기 |
| `token` | 앞의 글 뒤에 붙여 보여 주기 |
| `done` | 안내를 결과로 바꾸거나 지우기 |
| `error` | 답을 끝까지 받지 못했다고 알리기 |

## 02. 예시 코드 읽기

```python
answer_box = st.empty()
answer = ""
with httpx.stream("GET", f"{API_URL}/books/12/intro/stream", timeout=60) as response:
    for name, data in read_events(response):
        if name == "token":
            answer += data["text"]
            answer_box.write(answer)
```

- `httpx.get` 은 응답이 끝날 때까지 기다립니다. `httpx.stream` 은 받은 줄부터 바로 읽습니다
- `read_events` 는 `event` 줄과 `data` 줄을 읽어 이벤트의 이름과 내용으로 바꿉니다
- `st.empty` 로 만든 자리에 지금까지 받은 글을 다시 쓰면, 글이 이어서 나오는 것처럼 보입니다

그래프의 진행 상황은 `st.status` 상자에 차례로 쌓습니다.

```python
box = st.status("답을 준비하고 있습니다", expanded=True)
for name, data in read_events(response):
    if name == "status":
        box.write(data["text"])
    elif name == "done":
        box.update(label="답이 도착했습니다", state="complete", expanded=True)
        st.write(data["answer"])
```

## 03. 예시 실행하기

3단계의 TODO 6~8 을 채운 서버가 켜져 있어야 합니다. 다른 터미널에서 이 폴더로 옮기고 화면을 켭니다.

```bash
uv run streamlit run 04_screen.py    # http://localhost:8501
```

- [ ] **조회하기** 를 눌러, 안내가 1초 보인 뒤 같은 자리가 배송 상태로 바뀌는지 보기
- [ ] 주문 번호를 999 로 바꿔 조회해, 안내 없이 오류가 보이는지 보기. 이벤트를 보내기 전에 404 로 답하기 때문입니다
- [ ] 상담에서 **물어보기** 를 눌러, 노드가 끝날 때마다 안내가 쌓이고 답이 나오는지 보기
- [ ] 질문을 "소설 추천해 줘" 로 바꿔 물어, 안내가 달라지는지 보기
- [ ] 책 소개에서 **한 번에 받기** 와 **실시간으로 받기** 를 차례로 눌러, 첫 글이 나온 시간 비교하기
- [ ] 오류가 나는 답에서 **받아 보기** 를 눌러, 글이 나오다 멈추고 오류 안내가 보이는지 보기

실습 02 의 `front/app.py` 에도 같은 `read_events` 가 있습니다. TODO 3 에서 `status`, `token`, `done` 을 한 함수에서 받아 쇼핑몰의 상담 화면을 만듭니다.
