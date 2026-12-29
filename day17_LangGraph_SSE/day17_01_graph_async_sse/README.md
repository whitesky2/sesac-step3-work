# 17일차 실습 01 Mock 모델, 비동기, SSE

온라인 서점의 상담을 예로 오늘 쓰는 개념을 하나씩 익힙니다. 코드 파일마다 개념 설명과 바로 실행되는 예시가 먼저 나오고, 그 개념을 따라 해 보는 TODO 가 이어집니다. 키는 저장소 맨 위 `.env` 의 `TIMELY_API_KEY`(질문 유형을 고르는 Jev)와 `UPSTAGE_API_KEY`(답을 쓰는 Solar)를 씁니다.

## 01. 파일 안내

| 단계 | 코드 | 배우는 것 | 교재 | TODO |
|---|---|---|---|---|
| 1 | `00_mock_basics.py`, `01_mock_test.py` | Mock 모델을 넣어 작은 함수 테스트하기, 같은 Mock 모델로 상담 그래프 테스트하기 | [1단계](docs/1_mock.md) | 1~3 |
| 2 | `02_async.py` | 동기 호출과 비동기 호출의 차이. 요청 다섯 개를 동시에 처리하기 | [2단계](docs/2_async.md) | 4~5 |
| 3 | `03_sse.py` | SSE 이벤트, 그래프의 진행 상황과 답의 글 보내기, 첫 토큰 시간, 오류 알리기 | [3단계](docs/3_sse.md) | 6~8 |
| 4 | `04_screen.py` | Streamlit 화면에서 이벤트를 받는 대로 보여 주기 | [4단계](docs/4_screen.md) | 실습 02 의 TODO 3 |

- `mock_models.py`: 1단계의 두 파일이 함께 쓰는 Mock 모델이 있습니다. 완성된 코드입니다
- `bookstore_graph.py`: 1단계에서 테스트할 상담 그래프가 있습니다. Jev 와 Solar 를 만드는 함수도 있어, 2단계와 3단계에서 가져다 씁니다. 완성된 코드입니다
- `bookstore.db`: 책 12권과 주문 세 건이 든 SQLite DB 입니다. 수업용으로 지어낸 데이터입니다
- `measure.py`: 서버에 요청을 보내고 걸린 시간을 측정하는 파일입니다. 이벤트는 받는 대로 보여 줍니다. 고치지 않습니다
- `requests.http`: 2단계와 3단계에서 보낼 요청입니다. VS Code 확장 **REST Client** 로 보냅니다

## 02. 실행

VS Code 에서 저장소 폴더 `sesac-step3-practice` 를 열고, 새 터미널에서 이 폴더로 옮깁니다.

```bash
cd 내작업/day17_LangGraph_SSE/day17_01_graph_async_sse
```

| 단계 | 명령 |
|---|---|
| 1 | 예시 `uv run python 00_mock_basics.py`, 테스트 `uv run pytest 00_mock_basics.py -v`. 마치면 `01_mock_test.py` 도 같은 방법으로 실행 |
| 2 | `uv run uvicorn 02_async:app` |
| 3 | `uv run uvicorn 03_sse:app` |
| 4 | 3단계 서버를 켜 둔 채 다른 터미널에서 `uv run streamlit run 04_screen.py` |

2단계와 3단계는 서버입니다. 코드를 고치면 저장하고 `Ctrl+C` 로 끈 뒤 다시 켭니다. 2단계를 마치면 서버를 끄고 3단계로 갑니다. 3단계 서버는 4단계까지 켜 둡니다.

## 03. 실습 순서

1. 단계의 교재를 열어 핵심 개념과 그림을 봅니다
2. 예시 코드를 읽고 실행합니다
3. 코드 파일의 TODO 를 채우고 다시 실행해 확인합니다

1단계를 마치면 `day17_02_shop_streaming` 폴더의 README 02절을 먼저 하고 돌아와 2~4단계를 합니다. 네 단계를 모두 마치면 서버를 끄고 같은 README 의 03절에서, 익힌 것으로 쇼핑몰의 상담 답을 실시간으로 보냅니다.
