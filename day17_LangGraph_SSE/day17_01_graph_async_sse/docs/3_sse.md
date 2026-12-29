# 3단계 SSE 로 답을 쓰는 대로 보내기

코드 파일: `03_sse.py`

이 단계를 마치면 모델이 답을 쓰는 대로 화면에 보내는 API 를 만들고, 첫 글이 얼마나 빨리 오는지 측정할 수 있습니다.

## 01. 답을 기다리는 화면

모델이 긴 답을 쓰는 데 3초가 걸리면, 고객은 3초 동안 빈 화면을 봅니다. 답을 쓰는 대로 보내면 전체 시간은 비슷해도 첫 글이 더 일찍 보입니다.

<img src="images/sse.webp" width="720" alt="한 번에 보내면 답을 다 쓸 때까지 화면이 비어 있고, SSE 로 보내면 첫 토큰부터 token 이벤트가 차례로 오고 done 이벤트로 끝나는 그림">

| 말 | 뜻 |
|---|---|
| SSE | 서버가 응답 하나를 열어 두고 이벤트를 차례로 보내는 방식 |
| 이벤트 | 서버가 보내는 소식 한 건. 종류(`event`)와 내용(`data`)으로 이루어짐 |
| 첫 토큰 시간(TTFT, Time To First Token) | 요청을 보낸 때부터 답의 첫 토큰을 받을 때까지 걸린 시간 |

### SSE 응답의 규칙

SSE 는 HTTP 응답으로 이벤트를 보내는 웹 표준입니다. 응답의 헤더와 본문을 이렇게 씁니다.

```text
Content-Type: text/event-stream
Cache-Control: no-cache
X-Accel-Buffering: no

event: token
data: {"text": "1번째 글"}

event: done
data: {}
```

| 헤더 | 하는 일 |
|---|---|
| `Content-Type: text/event-stream` | SSE 응답이라고 알림. 꼭 있어야 함 |
| `Cache-Control: no-cache` | 저장해 둔 옛 응답을 그대로 쓰지 않게 함 |
| `X-Accel-Buffering: no` | 서버 앞에 둔 Nginx 에, 이벤트를 모으지 말고 바로 보내라고 알림 |

- 본문은 `event:` 에 종류를, `data:` 에 내용을 적고, **빈 줄**로 이벤트 한 건을 끝냅니다. 종류는 생략할 수 있습니다
- 종류의 이름과 내용은 서버를 만드는 사람이 정합니다. 여기서는 글을 `token`, 끝을 `done` 으로 정했습니다
- `EventSourceResponse` 를 쓰면 FastAPI 가 세 헤더와 빈 줄을 넣어 주므로 직접 적지 않습니다

**참고:** Nginx 는 서버 앞에서 요청을 먼저 받아 FastAPI 로 넘기고, 응답을 돌려주는 웹 서버입니다. 주고받는 내용을 암호화하고(HTTPS), 요청을 여러 서버로 나누는 일도 합니다. 기본 설정에서는 응답을 모았다가 보내므로 SSE 에는 위 헤더를 넣습니다. 오늘 실습에서는 쓰지 않습니다.

## 02. 예시 코드 읽기

```python
@app.get("/count/stream", response_class=EventSourceResponse)
async def stream_count() -> AsyncIterable[ServerSentEvent]:
    for number in range(1, 6):
        await asyncio.sleep(0.5)
        yield make_event("token", {"text": f"{number}번째 글"})
    yield make_event("done", {})
```

- `response_class=EventSourceResponse` 는 이 응답을 SSE 로 보내라는 뜻입니다
- `yield` 할 때마다 이벤트 한 건을 보내고, `return` 과 달리 함수를 이어서 실행합니다

## 03. 이벤트가 오는 것 보기

`uv run uvicorn 03_sse:app` 으로 서버를 켭니다. 보는 곳에 따라 이벤트가 보이는 때가 다릅니다.

| 보는 곳 | 이벤트가 보이는 때 | 쓰는 때 |
|---|---|---|
| 크롬 주소창 | 오는 대로 | 이벤트의 형식을 볼 때 |
| `measure.py` | 오는 대로, 걸린 시간과 함께 | 첫 글이 온 시간을 볼 때 |
| `requests.http` | **응답이 끝난 뒤 한꺼번에** | 상태 코드, 헤더, 이벤트의 순서를 볼 때 |

- [ ] 크롬 주소창에 `http://127.0.0.1:8000/count/stream` 을 넣어, 0.5초마다 이벤트가 하나씩 늘어나는지 보기
- [ ] 다른 터미널에서 `uv run python measure.py /count/stream` 을 실행해, 이벤트마다 받은 시간 보기

  ```text
   0.51초  token  {"text": "1번째 글"}
   1.01초  token  {"text": "2번째 글"}
   ...
   2.52초  done  {}
  요청 1: 상태 코드 200, 첫 글 0.51초, 끝 2.52초
  ```

- [ ] `requests.http` 에서 같은 요청을 보내, 2.5초 뒤에 이벤트 여섯 개가 한꺼번에 나오는지 보기. 응답 위쪽에서 `content-type: text/event-stream` 헤더도 찾아봅니다
- [ ] 크롬에서 `http://127.0.0.1:8000/books/12/intro` 를 열어, 답이 한꺼번에 나오는지 보기

## 04. 스트리밍을 시작하기 전에 404 로 답하기

상태 코드는 응답의 맨 앞에 한 번만 보냅니다. 이벤트를 보내기 시작하면 이미 200 을 보낸 뒤라 404 로 바꿀 수 없습니다. 그래서 책이 있는지는 의존성 `make_intro_prompt` 가 먼저 확인합니다. 로그인 확인도 같은 이유로 의존성에서 합니다.

- [ ] 크롬에서 `http://127.0.0.1:8000/orders/501/delivery/stream` 을 열어, 안내가 먼저 나오고 1초 뒤에 배송 상태가 나오는지 보기
- [ ] 주소의 501 을 999 로 바꿔, 이벤트 대신 404 와 안내 문장이 오는지 보기

## 05. 이벤트로 보내는 것

답의 글만 보내지 않습니다. 첫 글이 나오기 전에는 그래프가 지금 하는 일을, 중간에 오류가 나면 오류를 알립니다.

| 이벤트 | 알리는 것 | 그래프나 모델에서 받는 방법 |
|---|---|---|
| `status` | 그래프의 진행 상황 | `graph.astream(입력, stream_mode="updates")`. 노드가 끝날 때마다 받음 |
| `token` | 답의 글 | `llm.astream(요청)`. 글이 나올 때마다 받음 |
| `error` | 중간에 난 오류 | `try` 와 `except` |
| `done` | 답이 끝난 것 | 반복이 끝난 뒤 |

## 06. 직접 하기

그래프의 진행 상황, 답의 글, 오류를 차례로 이벤트로 보냅니다. 코드를 고칠 때마다 서버를 다시 켭니다.

- [ ] TODO 6: `stream_chat` 의 데코레이터를 적고, 1단계 상담 그래프의 노드가 끝날 때마다 `status` 이벤트로 알리기. 답은 `done` 이벤트로 보냅니다
- [ ] `uv run python measure.py "/chat/stream?question=주문한 책 언제 와요?"` 를 실행해, `status` 두 건이 하나씩 오고 답이 마지막에 오는지 보기. 배송 조회 노드에서 1초 기다리므로, 두 번째 안내는 첫 번째보다 1초쯤 뒤에 옵니다
- [ ] 질문을 "상담원과 이야기하고 싶어요" 로 바꿔, 지나는 노드에 따라 `status` 가 한 건으로 줄어드는지 보기
- [ ] TODO 7: `stream_intro` 의 데코레이터를 적고, `llm.astream` 이 주는 글을 `token` 이벤트로 보낸 뒤 `done` 이벤트로 끝내기
- [ ] 크롬에서 `http://127.0.0.1:8000/books/12/intro/stream` 을 열어, 책 소개가 이어서 나오는지 보기
- [ ] 두 방식의 첫 글 시간 비교하기

  ```bash
  uv run python measure.py /books/12/intro
  uv run python measure.py /books/12/intro/stream
  ```

- [ ] TODO 8 을 고치기 전에 `uv run python measure.py /broken/stream` 을 실행해, 글이 나오다 `done` 없이 끝나는지 보기. 상태 코드가 200 이라, 상태 코드만 보아서는 오류를 알 수 없습니다
- [ ] TODO 8: `stream_broken` 에서 오류를 잡아 `error` 이벤트로 알리기
- [ ] 같은 명령을 다시 실행해 마지막에 `error` 이벤트가 오는지 보기

서버가 켜지지 않고 `Invalid args for response field` 가 보이면 함수 본문에 `yield` 가 없는 것입니다. 이벤트에 `raw_data` 라는 글자가 보이면 데코레이터에 `response_class` 가 빠진 것입니다.

한 번에 보내면 첫 글과 끝의 시간이 같고, SSE 로 보내면 첫 글이 훨씬 먼저 옵니다. 모델이 쓰는 글의 길이가 매번 달라 전체 시간은 조금씩 다릅니다.
