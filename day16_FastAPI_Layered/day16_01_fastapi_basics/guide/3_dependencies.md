# 3단계 의존성과 lifespan 으로 상담 챗봇 만들기

코드 파일: `03_dependencies.py`

이 단계를 마치면 DB 연결, 고객 확인, 질문 검사처럼 엔드포인트가 실행되기 전에 할 일을 의존성으로 붙이고, 모든 요청이 함께 쓰는 챗봇은 앱이 켜질 때 한 번만 준비할 수 있습니다.

## 01. 챗봇 API 에 필요한 준비와 확인

- 1, 2단계에서는 함수마다 DB 연결을 열고 닫았습니다. 연결 코드를 반복해서 적었고, 닫기 전에 오류가 나면 연결이 열린 채로 남습니다
- LLM 을 쓰는 챗봇은 답할 때마다 비용이 듭니다. 답을 만들기 전에 누가 보냈는지, 너무 많이 보내지 않았는지, 질문이 비어 있지 않은지 확인해야 합니다
- 챗봇은 하나를 만들어 모든 요청이 함께 쓸 수 있습니다. 요청마다 새로 만들 필요가 없습니다

## 02. 의존성과 lifespan

### 의존성: 필요한 것을 FastAPI 가 넣어 주기

<img src="../images/stage3.webp" width="720" alt="요청이 오면 get_connection 이 연결을 열어 read_book 에 넣어 주고, 함수가 끝나면 get_connection 이 연결을 닫는 그림">

**의존성**은 함수가 일할 때 필요한 것입니다. FastAPI 가 준비해 함수에 넣어 줍니다. 엔드포인트 함수는 필요하다고 적기만 합니다.

### 이 단계의 챗봇

`BookChatbot`(`utils/chatbot.py`)은 책(Book)을 추천하는 챗봇(Chatbot)입니다. Solar 가 서점의 책 목록을 보고 답합니다. 키는 저장소 맨 위 `.env` 의 `UPSTAGE_API_KEY` 를 읽고, 답할 때마다 비용이 듭니다.

### 챗봇 앞에서 고객과 질문 확인하기

<img src="../images/stage3_chain.webp" width="720" alt="요청이 get_customer, check_chat_limit, 질문 검사, chat 을 차례로 지나고, 키가 틀리면 401, 질문 횟수가 한도를 채웠으면 429, 빈 질문은 422, 주민등록번호가 든 질문은 400 으로 멈추는 그림">

의존성 함수도 다른 의존성을 받을 수 있습니다. `check_chat_limit` 은 `get_customer` 가 찾은 고객을 받습니다. 앞의 확인에서 막히면 오류로 응답하고, 뒤의 함수는 실행되지 않습니다.

| 검사할 것 | 맡는 곳 | 막힐 때 |
|---|---|---|
| 비어 있는지, 너무 긴지 | 요청 스키마 `ChatRequest` | 422 |
| 주민등록번호처럼 받지 않을 내용이 있는지(입력 가드레일) | 의존성 `check_question` | 400 |
| 누가 보냈는지 | 의존성 `get_customer` | 401 |
| 너무 많이 보냈는지 | 의존성 `check_chat_limit` | 429 |

어느 검사에서 막혀도 엔드포인트 함수가 실행되지 않아 Solar 호출 비용이 들지 않습니다.

### lifespan: 앱이 켜질 때 한 번만 준비하기

<img src="../images/stage3_lifespan.webp" width="720" alt="요청마다 준비하는 방식과, 앱이 켜질 때 한 번 준비해 모든 요청이 함께 쓰는 lifespan 방식을 비교한 그림">

**lifespan** 은 앱이 켜질 때부터 꺼질 때까지의 구간입니다. 켜질 때 한 번 준비하면 키가 없는 것 같은 문제를 질문을 받기 전에 알 수 있습니다. 모델 파일을 읽느라 준비가 몇 초씩 걸리는 챗봇이라면 응답도 빨라집니다.

| 앱이 켜질 때 한 번 | 요청마다 |
|---|---|
| 챗봇(LLM, 에이전트) 만들기, 모델 파일 읽기, 설정 읽기 | DB 연결, 책 목록 읽기, 고객 확인, 질문 횟수 확인 |

책 목록은 요청마다 DB 에서 읽습니다. 켜질 때 한 번만 읽어 두면 가격을 고쳐도 서버를 다시 켤 때까지 옛 가격으로 답합니다.

### DB 연결을 여닫는 때

연결 하나를 lifespan 에 두고 모든 요청이 함께 쓰지는 않습니다. 한 요청이 저장하던 것이 다른 요청의 저장과 섞일 수 있습니다. 그래서 요청마다 연결을 따로 씁니다. 연결을 준비하는 방법은 DB 에 따라 다릅니다.

| DB | 앱이 켜질 때 한 번(lifespan) | 요청마다 |
|---|---|---|
| SQLite(파일) | 없음. 파일을 여는 것이라 보통 1ms 도 걸리지 않습니다 | 연결을 열고 닫기 |
| PostgreSQL 같은 DB 서버 | 연결 여러 개를 미리 열어 모아 두기(연결 풀) | 연결 하나를 빌려 쓰고 돌려주기 |

## 03. 예시 코드 읽기

### DB 연결

```python
def get_connection():
    connection = open_connection()   # 준비
    try:
        yield connection             # 엔드포인트 함수에 넣어 주기
    finally:
        connection.close()           # 정리

ConnectionDep = Annotated[sqlite3.Connection, Depends(get_connection)]
```

- `finally` 에 두었으므로 404 로 끝난 요청에서도 연결을 닫습니다
- `ConnectionDep` 은 "값의 종류는 DB 연결이고, `get_connection` 이 만든다"는 뜻입니다. `Annotated` 의 첫 자리에는 `get_connection` 이 `yield` 로 넘기는 값의 타입을 적습니다
- `read_book(book_number: int, connection: ConnectionDep)` 처럼 인자에 적으면, FastAPI 가 `get_connection()` 을 호출해 `yield` 한 연결을 `connection` 에 넣어 줍니다. 직접 호출하지 않습니다

### 챗봇 준비

```python
ChatbotDep = Annotated[BookChatbot, Depends(get_chatbot, scope="lifespan")]
```

- `scope="lifespan"` 을 적으면 `get_chatbot` 을 앱이 켜질 때 한 번 실행합니다. `yield` 뒤는 앱이 꺼질 때 실행합니다
- `chatbot.close()` 는 Solar 와 맺은 연결을 닫습니다. 요청마다 닫지 않고, 다 쓴 뒤 앱이 꺼질 때 한 번 닫습니다
- 책 목록은 `BooksDep` 으로 요청마다 따로 받아 `chatbot.answer(request.question, books)` 로 넘깁니다

### 질문 검사

```python
class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=200)

def check_question(request: ChatRequest) -> ChatRequest:
    if RESIDENT_NUMBER.search(request.question):
        raise HTTPException(status_code=400, ...)
    return request

CheckedRequestDep = Annotated[ChatRequest, Depends(check_question)]
```

- `str_strip_whitespace=True` 는 앞뒤 공백을 지운 뒤 검사하게 합니다. 이 설정이 없으면 공백 세 칸인 질문이 한 글자 이상이라 통과합니다
- 의존성 함수도 요청 본문을 받을 수 있습니다. 스키마에 맞지 않으면 `check_question` 도 실행되지 않습니다
- `guest_chat(request: CheckedRequestDep, ...)` 처럼 적으면 두 검사를 모두 통과한 요청만 들어옵니다

### 고객 등록과 키 발급

```python
api_key = secrets.token_urlsafe(24)
saved = connection.execute("INSERT OR IGNORE INTO customers ...", ...)
if saved.rowcount == 0:
    raise HTTPException(status_code=409, detail="이미 등록한 이메일입니다.")
```

- 키는 서버가 만듭니다. `1`, `2` 같은 번호나 이름으로 만들면 남이 짐작할 수 있어, 무작위 글자를 만드는 `secrets` 를 씁니다
- 키는 등록할 때 한 번만 보여 줍니다. 고객은 받은 키를 적어 두고 요청 헤더에 담아 보냅니다
- 같은 이메일은 DB 의 `UNIQUE` 가 막습니다. 저장한 행이 0개이면 409 로 답합니다

### 고객 확인

```python
def get_customer(connection: ConnectionDep, x_api_key: Annotated[str | None, Header()] = None):
```

- `Header()` 는 값을 요청 헤더에서 받는다는 뜻입니다. 인자 `x_api_key` 에는 헤더 `X-API-Key` 의 값이 들어옵니다
- 한 요청에서 여러 함수가 `ConnectionDep` 을 받아도 연결은 한 번만 엽니다

### lifespan 을 쓰는 두 방식

`scope="lifespan"` 은 2026년 12월에 나온 FastAPI 0.166 에서 생겼습니다. 그전에는 `lifespan` 함수를 만들어 앱에 넘겼고, 이 방식도 그대로 쓸 수 있습니다. 다른 예제나 Codex 의 코드에서는 이 모양을 자주 봅니다.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.chatbot = BookChatbot()   # 켜질 때
    yield
    app.state.chatbot.close()           # 꺼질 때

app = FastAPI(lifespan=lifespan)
```

| | `lifespan` 함수 | `Depends(..., scope="lifespan")` |
|---|---|---|
| 준비한 것을 두는 곳 | `app.state` | FastAPI 가 보관 |
| 꺼내 쓰는 법 | `request.app.state.chatbot` | 함수의 인자 `chatbot: ChatbotDep` |
| 켜질 때와 꺼질 때 | `yield` 앞과 뒤 | `yield` 앞과 뒤 |

이 수업은 FastAPI 공식 문서가 권하는 오른쪽 방식을 씁니다. 함수에 필요한 것이 인자에 드러납니다.

## 04. 예시 실행하기

`uv run uvicorn 03_dependencies:app` 으로 서버를 켭니다. 요청은 `requests.http` 의 3단계에 있습니다.

- [ ] 요청을 보내기 전에 서버 터미널에 `챗봇을 준비합니다` 가 한 번 나온 것 보기. 키가 없으면 `RuntimeError: UPSTAGE_API_KEY 를 찾지 못했습니다.` 로 켜지지 않습니다
- [ ] 코드에서 `read_book` 을 1단계의 `read_book` 과 비교해, 연결을 열고 닫는 두 줄이 없어진 것 보기
- [ ] `GET /books/12` 를 보내고 번호를 `999` 로 바꿔 한 번 더 보내기. 404 로 끝나도 `DB 연결을 닫습니다` 가 나옵니다
- [ ] `POST /guest/chat` 을 두 번 보내 Solar 의 답 보기. `DB 연결을 엽니다` 는 요청마다 나오고, `챗봇을 준비합니다` 는 다시 나오지 않습니다
- [ ] 빈 질문과 공백만 있는 질문은 422, 주민등록번호가 든 질문은 400 인 것 보기. 이때 서버 터미널에 `챗봇이 답을 만듭니다` 가 나오지 않습니다. 422 일 때는 `질문을 검사합니다` 도 나오지 않습니다
- [ ] `GET /me` 를 키 `hong-key` 로 보내 홍길동의 정보를, 틀린 키로 보내 401 을 보기
- [ ] `POST /customers` 로 고객을 등록하고 받은 `api_key` 를 `requests.http` 의 `@my_key` 에 붙여 넣은 뒤, 그 키로 `GET /me` 보내기
- [ ] 같은 이메일로 한 번 더 등록해 409 를 보기

## 05. 직접 하기

### 키 재발급

- [ ] TODO 7: `reissue_key` 를 채워 `POST /me/key` 로 새 키 받기. 쓰던 키로 `GET /me` 를 보내면 401, 새 키를 `@my_key` 에 붙여 넣고 보내면 200 입니다

### 고객만 쓰는 상담

`/guest/chat` 은 누구나 몇 번이든 질문할 수 있어, 많이 보내는 만큼 비용이 늘어납니다. 고객만 1분에 정해진 횟수까지 질문할 수 있는 `/chat` 을 완성합니다.

- [ ] TODO 8: `check_chat_limit` 을 채우기. 한도를 채웠으면 429 로 답합니다. 확인은 TODO 9 를 마친 뒤 아래 "요청이 멈추는 곳" 에서 합니다
- [ ] TODO 9: `chat` 을 채워 답을 돌려주고 대화를 저장하기. `commit()` 하지 않으면 저장되지 않아 네 번째 질문도 200 입니다
- [ ] 요청이 멈추는 곳 보기. `requests.http` 의 "요청이 멈추는 곳" 을 1번부터 보내, 상태 코드와 서버 터미널의 로그를 표와 비교합니다. 3번은 1분을 기다린 뒤 네 번 이어서 보냅니다. 첫 질문을 보낸 지 1분이 지나면 다시 200 입니다

| 보낼 요청 | 상태 코드 | 멈춘 곳 | 서버 터미널에 나오는 확인 로그 |
|---|---|---|---|
| 1. 키가 틀린 질문 | 401 | 고객 확인 | `고객을 확인합니다` |
| 2. 비어 있는 질문 | 422 | 질문 검사(요청 스키마) | `고객을 확인합니다`, `질문 횟수를 확인합니다` |
| 3. 1분 안에 네 번째 질문 | 429 | 질문 횟수 확인 | `고객을 확인합니다`, `질문 횟수를 확인합니다` |
| 4. 999번 책 조회 | 404 | 엔드포인트 함수 | 없음(키 없이 조회) |
| 5. 12번 책 조회 | 200 | 끝까지 통과 | 없음(키 없이 조회) |

1번과 2번 요청, 3번의 네 번째 요청에서는 `챗봇이 답을 만듭니다` 가 나오지 않습니다.

- [ ] TODO 10: `read_my_chats` 를 채우기. `kim-key` 로도 `/chat` 을 한 번 보낸 뒤 `/chats` 를 `hong-key` 와 `kim-key` 로 보내 자기 대화만 나오는 것 보기
- [ ] `Ctrl+C` 로 서버를 끄면 `[꺼질 때] 챗봇을 정리합니다` 가 나오는 것 보기

<details>
<summary><b>참고자료: 400, 401, 409, 429</b> (눌러서 펼치기)</summary>

| 상태 코드 | 뜻 | 이 단계에서 정하는 곳 |
|---|---|---|
| 400 | 형식은 맞지만 서버가 받지 않기로 한 요청입니다 | `check_question` |
| 401 | 누가 보냈는지 확인할 수 없습니다 | `get_customer` |
| 409 | 이미 있는 것과 겹칩니다 | `create_customer` |
| 429 | 정해진 시간에 너무 많이 보냈습니다 | `check_chat_limit` |

질문 여러 개를 동시에 보내면 저장하기 전에 횟수를 세어 한도를 조금 넘을 수 있습니다. 실제 서비스에서는 확인과 기록을 한 번에 처리합니다.

실제 서비스에서는 키를 그대로 저장하지 않습니다. 되돌릴 수 없게 바꾼 값(해시)을 저장하고, 받은 키도 같은 방법으로 바꿔 견줍니다.

</details>
