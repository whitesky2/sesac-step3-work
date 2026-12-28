# 16일차 FastAPI 와 Layered 아키텍처

이 폴더에서 하는 일은 아래와 같습니다.

1. FastAPI 를 세 단계로 익힙니다. 엔드포인트, 경로 매개변수와 쿼리 스트링, 스키마, 의존성과 lifespan 을 온라인 서점 API 로 익힙니다.
2. 쇼핑몰 API 를 만듭니다. 실제 서비스처럼 주소 묶음마다 파일을 나누고, 상품과 후기 목록을 한 쪽씩 보냅니다.
3. 같은 쇼핑몰을 API 계층, 서비스 계층, 에이전트 계층, 데이터 접근 계층으로 나눕니다. 회원 가입과 로그인, 주문, 상담 에이전트, Streamlit 화면이 있는 완성된 서비스를 먼저 실행해 보고, 주문 취소 기능을 더합니다.

실습은 `내작업/`에 복사된 이 폴더에서 합니다. 실습 순서와 과제 안내는 강의 사이트의 "16일차 함께 따라 하기 실습", "16일차 과제형 실습" 문서에 있습니다. 키는 저장소 맨 위 `.env` 하나에만 둡니다. 실습 01 의 3단계, 실습 03 전체, 과제의 4단계부터 `UPSTAGE_API_KEY` 를 씁니다.

## 파일 안내

| 구분 | 파일 또는 폴더 | 하는 일 |
|---|---|---|
| 함께 따라 하기 실습 | `day16_01_fastapi_basics/` | 실습 01: 단계마다 교재(`guide/`)를 보며 예시를 실행하고 TODO 를 채웁니다(먼저 합니다). 안내는 폴더의 `README.md` |
| 함께 따라 하기 실습 | `day16_02_shop_routers/` | 실습 02: 쇼핑몰 API 를 주소 묶음마다 `APIRouter` 로 나누고 앱에 등록합니다. 교재는 `docs/shop_api.md`, 안내는 폴더의 `README.md` |
| 함께 따라 하기 실습 | `day16_03_layered_service/` | 실습 03: 계층으로 나눈 쇼핑몰 서비스를 실행해 보고, TODO 네 개를 채워 주문 취소 기능을 만듭니다. 화면은 `front/` 의 Streamlit 앱입니다. 안내는 폴더의 `README.md` |
| 과제형 실습 | `day16_hw_01_virtual_idol/` | 과제 01 바이브코딩: 내가 만든 아이돌과 대화하고 사진도 받는 버추얼 아이돌 챗봇(필수 1~6단계, 심화 2개). 할 일과 제출 전 확인은 폴더의 `README.md` 에 있습니다 |

패키지와 `.venv` 는 저장소 맨 위에 하나만 있고 모든 실습 폴더가 함께 씁니다. 명령은 실습하는 폴더로 옮긴 뒤 실행합니다.

```bash
cd 내작업/day16_FastAPI_Layered/day16_01_fastapi_basics
uv run uvicorn 01_first_app:app
```

한 실습을 마치면 `Ctrl+C` 로 서버를 끄고 다음 폴더로 옮깁니다. 서버를 켜는 명령은 폴더마다 다릅니다.

| 폴더 | 서버 켜기 |
|---|---|
| `day16_01_fastapi_basics` | `uv run uvicorn 01_first_app:app`(단계마다 파일 이름만 바꿈) |
| `day16_02_shop_routers` | `uv run uvicorn main:app` |
| `day16_03_layered_service` | `uv run uvicorn app.main:app` |
