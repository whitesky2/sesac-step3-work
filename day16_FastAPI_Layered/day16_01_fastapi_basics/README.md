# 16일차 실습 01 FastAPI 기초

온라인 서점 API 를 만들며 FastAPI 를 세 단계로 익힙니다. 코드 파일마다 위쪽에는 바로 실행되는 예시가, 아래쪽에는 데코레이터와 본문을 직접 채울 TODO 함수가 있습니다. 데이터는 모두 SQLite DB 에서 읽고 저장합니다. 3단계의 챗봇은 Solar 가 답하므로 저장소 맨 위 `.env` 의 `UPSTAGE_API_KEY` 를 씁니다.

## 01. 파일 안내

| 단계 | 코드 | 배우는 것 | 교재 | TODO |
|---|---|---|---|---|
| 1 | `01_first_app.py` | 첫 엔드포인트, 경로 매개변수와 쿼리 스트링, DB 조회, 404 | [1단계](guide/1_first_app.md) | 1~4 |
| 2 | `02_schemas.py` | 요청 스키마와 422, 응답 스키마, DB 저장 | [2단계](guide/2_schemas.md) | 5~6 |
| 3 | `03_dependencies.py` | Solar 로 답하는 상담 챗봇: 의존성(DB 연결, 질문 검사 400, 키 발급 409, 고객 확인 401, 질문 횟수 429), lifespan | [3단계](guide/3_dependencies.md) | 7~10 |

- `requests.http`: 단계마다 서버에 보낼 요청을 모아 둔 파일입니다
- `utils/`: 샘플 DB 를 만드는 코드와 Solar 로 답하는 챗봇입니다. 미리 제공하는 파일이라 고치지 않습니다. 책, 주문, 후기는 수업용으로 만든 가상 데이터입니다
- `bookstore.db`: 서버를 켜면 생기는 SQLite DB 파일입니다. 처음 상태로 되돌리려면 서버를 끄고 지웁니다

## 02. 서버 켜기와 요청 보내기

### 서버 켜고 끄기

VS Code 의 **File > Open Folder** 로 저장소 폴더 `sesac-step3-practice` 를 엽니다. 파이썬 인터프리터로 맨 위 `.venv` 를 고릅니다. 새 터미널에서 이 실습 폴더로 옮긴 뒤 서버를 켭니다. 단계마다 명령의 파일 이름만 바뀝니다.

```bash
cd 내작업/day16_FastAPI_Layered/day16_01_fastapi_basics
uv run uvicorn 01_first_app:app
```

- `01_first_app:app` 은 `01_first_app.py` 파일 안의 `app` 을 뜻합니다
- `Uvicorn running on http://127.0.0.1:8000` 이 보이면 서버가 켜진 것입니다
- 코드를 고치면 저장하고, 터미널에서 `Ctrl+C` 로 서버를 끈 뒤 다시 켭니다
- 다음 단계로 넘어갈 때도 서버를 먼저 끕니다. 켜 둔 채로 다음 서버를 켜면 포트 8000 이 이미 쓰이고 있다는 오류가 납니다
- 패키지는 저장소 맨 위 `.venv` 하나에 설치되어 있습니다. 실습 폴더에서 `uv run` 을 실행하면 위로 올라가 이 환경을 씁니다

### 자동 문서 보기

FastAPI 는 코드에 적은 요청의 목록과 형식을 보여 주는 문서를 저절로 만듭니다. 서버를 켠 채 브라우저로 아래 주소를 엽니다.

| 주소 | 보이는 것 |
|---|---|
| http://127.0.0.1:8000/docs | 요청 목록. 요청을 직접 보내 볼 수 있습니다 |
| http://127.0.0.1:8000/redoc | 같은 내용을 읽기 좋게 정리한 문서 |

1. 보낼 요청을 눌러 펼치고 **Try it out** 을 누릅니다
2. 값을 넣고 **Execute** 를 누릅니다
3. **Server response** 에서 상태 코드(Code)와 응답 본문(Response body)을 봅니다

<img src="images/docs_get.webp" width="600" alt="자동 문서에서 GET /categories 를 펼쳐 Execute 를 누르고 상태 코드 200 과 응답 본문을 보는 화면">

TODO 의 데코레이터를 채우고 서버를 다시 켠 뒤 새로 고치면, 새 요청이 목록에 나옵니다.

### requests.http 로 요청 보내기

자동 문서로 요청을 한 번 보낸 다음부터는 VS Code 의 `requests.http` 에서 보냅니다. 보낸 요청이 파일에 남아 값을 바꿔 다시 보내기 쉽고, 응답의 상태 코드, 헤더, 본문이 한 화면에 나옵니다.

- [ ] VS Code 왼쪽의 **Extensions** 에서 `REST Client` 를 검색해 **Install** 누르기. 만든 사람이 Huachao Mao 인 것을 고릅니다
- [ ] 서버를 켠 채 `requests.http` 를 열고, 요청 위의 **Send Request** 를 누르기. 응답은 오른쪽 창에 나옵니다

<img src="images/rest_client.webp" width="720" alt="requests.http 에서 제목에 엑셀이 든 책을 요청하고 오른쪽 창에서 상태 코드 200 과 JSON 응답을 보는 VS Code 화면">

아래 단계에 나오는 `/books/abc` 같은 주소로 보내려면 그 단계 요청의 주소를 고칩니다. TODO 를 확인할 때는 `###` 줄을 하나 더하고 그 아래에 내 요청을 적습니다. 켜 둔 서버와 같은 단계의 요청을 골라야 원하는 응답이 옵니다.

## 03. 실습 순서

1단계부터 차례로 합니다. 단계마다 `guide/` 의 교재를 열고 같은 순서로 진행합니다.

1. 핵심 개념을 그림으로 봅니다
2. 예시 코드를 읽고, 서버를 켜 요청을 보내 봅니다
3. 코드 파일 아래쪽의 TODO 를 채우고 다시 요청을 보내 확인합니다

VS Code 에서 교재를 보기 좋게 열려면 파일을 연 뒤 오른쪽 위의 **Open Preview to the Side** 를 누릅니다.

## 04. 실습 02 로 넘어가기

서버를 `Ctrl+C` 로 끄고 `day16_02_shop_routers` 폴더로 넘어갑니다. 여기서 배운 것으로 쇼핑몰 API 를 만들고, 실제 서비스처럼 주소 묶음마다 파일을 나눕니다.

이 폴더는 연습이라 과제로 따로 내지 않습니다. 과제는 `day16_hw_01_virtual_idol` 폴더의 `README.md` 에 있습니다.
