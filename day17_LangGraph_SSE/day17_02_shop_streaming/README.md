# 17일차 실습 02 쇼핑몰 실시간 상담

어제 실습 03 쇼핑몰의 상담을 바꾼 서비스입니다. 질문 유형마다 다른 노드로 가는 상담 그래프가 답하고, 대화를 저장해 이어서 물을 수 있습니다. 여기에 서비스, API, 화면 코드를 더해 **답이 실시간으로 나오는 상담**을 만듭니다.

<img src="docs/images/shop_graph.webp" width="720" alt="질문 분류 노드에서 상품 추천은 상품 찾기, 주문 문의는 주문 찾기, 상담원 연결은 상담원 연결 노드로 가고, 앞의 둘은 답 쓰기 노드를 지나 끝나는 그림">

## 01. 어제와 달라진 파일

| 계층 | 파일 | 달라진 것 | 오늘 만들 것 |
|---|---|---|---|
| 화면 | `front/app.py` | 이벤트를 읽는 `read_events` | TODO 3 받는 대로 보여 주기 |
| API | `app/api/chat.py` | `POST /chat` 을 `async def` 로 바꿈 | TODO 2 `POST /chat/stream` |
| 서비스 | `app/services/chat_service.py` | 상담 그래프를 실행함. 회원 번호와 대화 이름으로 대화를 구분함 | TODO 1 진행 상황과 답의 글 고르기 |
| 에이전트 | `app/agents/shop_graph.py` | 어제의 `shop_agent.py`, `tools.py` 자리. 상담 그래프 | - |
| 공용 | `app/core/deps.py` | 앱이 켜질 때 분류기 Jev, 체크포인터, 그래프를 만듦 | - |

회원, 상품, 주문, 관리자 기능은 어제와 같습니다. 어제 만든 주문 취소도 들어 있습니다. 대화는 서버를 켤 때 생기는 `checkpoint.db` 에 저장됩니다.

## 02. 실행

실습 01 의 1단계를 마친 뒤에 합니다. 새 터미널을 열어 이 폴더로 옮기고 API 서버를 켭니다.

```bash
cd 내작업/day17_LangGraph_SSE/day17_02_shop_streaming
uv run uvicorn app.main:app    # 자동 문서는 http://127.0.0.1:8000/docs
```

연습용 계정은 어제와 같습니다. 고객은 `hong` / `hong1234`(주문 있음), `park` / `park1234`(주문 없음), 관리자는 `admin` / `admin1234` 입니다.

- [ ] `requests.http` 에서 고객 로그인을 보낸 뒤, 상담 요청 네 개를 차례로 보내기
- [ ] 응답의 `question_type` 과 서버 터미널의 노드 로그가 위 그림과 같은지 보기
- [ ] 두 번째 요청 "그중에서 재고가 가장 많은 것은?" 이 앞 대화에 이어서 답하는지 보기. `conversation_id` 가 같기 때문입니다
- [ ] `app/agents/shop_graph.py` 를 열어 실습 01 의 `bookstore_graph.py` 와 비교하기. `async def` 와 `await` 는 실습 01 의 2단계에서 배웁니다

여기까지 하면 서버를 끄고 실습 01 의 2~4단계로 돌아갑니다.

## 03. TODO 실시간 상담 만들기

<img src="docs/images/layers.webp" width="720" alt="상담 그래프가 내보낸 값에서 서비스 계층이 보낼 것을 고르고, API 계층이 SSE 이벤트로 바꾸고, 화면이 받는 대로 보여 주는 그림. 서비스, API, 화면이 TODO 1, 2, 3">

먼저 `docs/api-spec.html` 을 브라우저로 열어 `POST /chat/stream` 의 명세를 봅니다. 보낼 이벤트는 세 종류입니다.

| 이벤트 | 내용 | 보내는 때 |
|---|---|---|
| `status` | `{"text": "상품을 찾고 있습니다"}` | 질문 분류 노드가 끝났을 때 |
| `status` | `{"text": "답을 쓰고 있습니다"}` | 찾기 노드가 끝났을 때. 상담원 연결에는 없음 |
| `token` | `{"text": "글"}` | 고객에게 보낼 글이 나올 때마다 |
| `done` | `{"question_type": "상품 추천"}` | 답이 끝났을 때 |

### TODO 1 서비스 계층

**목표:** `app/services/chat_service.py` 의 `stream` 에서 그래프의 진행 상황은 `status` 로, 고객에게 보낼 글은 `token` 으로 돌려주고, 끝나면 `done` 을 돌려줍니다.

- [v] `updates` 모드로 온 값에서 찾기 노드(`FIND_NODES`)가 끝난 것을 보고 `status` 돌려주기. 고객은 답이 나오기 전에 지금 하는 일을 봅니다
- [v] `messages` 모드로 온 값에서 답을 만드는 노드(`ANSWER_NODES`)의 글만 `token` 으로 돌려주기. 노드를 이름으로 정해 두면, 글을 만드는 노드가 추가되어도 그 글이 답에 섞이지 않습니다
- [v] 반복이 끝난 뒤 `yield` 로 `done` 을 질문 유형과 함께 돌려주기

### TODO 2 API 계층

**목표:** 명세대로 `app/api/chat.py` 에 `POST /chat/stream` 을 만듭니다.

- [v] `chat_stream` 위에 데코레이터를 적고, 서비스가 돌려준 값을 이벤트로 바꿔 보내기
- [v] 서버를 다시 켜고 고객 로그인을 보낸 뒤, `requests.http` 의 TODO 1~2 요청 보내기
- [v] 이벤트가 `status` 둘, `token` 여러 개, `done` 하나 순서로 오는지 보기. `requests.http` 는 응답이 끝난 뒤 한꺼번에 보여 줍니다
- [v] 다른 터미널에서 이 폴더로 옮겨 `uv run python watch_chat.py "재고가 있는 의자를 추천해 줘"` 를 실행해, 이벤트가 하나씩 오는 것과 걸린 시간 보기
- [v] 로그인 토큰 없이 보내면 401, 빈 질문을 보내면 422 인지 보기

| 보이는 것 | 확인할 곳 |
|---|---|
| `Not Found` | `chat_stream` 위의 데코레이터 |
| 서버가 켜지지 않고 `Invalid args for response field` | `chat_stream` 본문의 `yield` |
| `event:` 줄이 없고 `{"data": ...}` 가 옴 | 데코레이터의 `response_class` |
| 이벤트가 `status` 하나뿐임 | TODO 1 |

### TODO 3 화면

**목표:** `front/app.py` 의 `show_answer` 에서 진행 상황과 답의 글을 받는 대로 보여 줍니다. 실습 01 의 4단계에서 본 방법을 한 함수에 모읍니다.

- [v] 이벤트 이름에 따라 진행 상황을 상자에 쌓기, 글 이어 붙이기, 답이 끝나면 상자의 제목 바꾸기
- [v] API 서버를 켜 둔 채, 다른 터미널에서 이 폴더로 옮겨 화면 켜기

  ```bash
  uv run streamlit run front/app.py    # http://localhost:8501
  ```

- [v] `hong` 으로 로그인해, **상담** 에서 "거실, 서재, 침실에 어울리는 의자를 하나씩 자세히 설명해 줘" 라고 묻기
- [v] 진행 상황 두 건이 상자에 먼저 쌓이고, 그 아래에 답이 이어서 나오는지 보기
- [v] 이어서 "그중 재고가 가장 많은 것은?" 이라고 물어, 앞에서 추천한 의자끼리 비교하는지 보기. **새 대화** 를 누르고 같은 질문을 하면 앞의 추천을 모른 채 답합니다

## 04. 확인할 것

- [ ] 데이터 접근 계층과 상담 그래프는 고치지 않았습니다. 답을 보내는 방식만 바뀌었기 때문입니다
- [ ] 로그인하지 않은 요청과 빈 질문은 스트리밍을 시작하기 전에 401, 422 로 막힙니다

## 데이터 출처

상품과 사진은 어제와 같은 [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)(Amazon.com 제공, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))입니다. 상품 이름은 짧은 한국어로 고쳤고, 재고와 회원, 주문은 연습용으로 지어낸 값입니다.
