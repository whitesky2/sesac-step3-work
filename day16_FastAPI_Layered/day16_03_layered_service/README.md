# 16일차 실습 03 계층으로 나눈 쇼핑몰 서비스

실습 02 의 쇼핑몰을 역할에 따라 계층으로 나누고 회원 가입, 주문, 상담 에이전트, 화면을 더한 서비스입니다. 계층마다 코드를 한 곳씩 더해 **주문 취소** 기능을 만듭니다.

<img src="docs/images/layers.webp" width="720" alt="요청이 API 계층, 서비스 계층, 에이전트 계층, 데이터 접근 순서로 지나고 공용 app/core 를 함께 쓰는 그림">

## 01. 계층과 파일 구조

| 계층 | 폴더 | 맡는 일 | 주문 취소에서 만들 것 |
|---|---|---|---|
| 화면 | `front/` | API 에 요청을 보내고 결과 보여 주기 | TODO 4 취소 버튼 |
| API | `app/api/` | 요청과 응답, 로그인 확인, 상태 코드 | TODO 3 엔드포인트 |
| 서비스 | `app/services/` | 쪽수 계산, 주문 규칙 같은 비즈니스 로직 | TODO 2 취소와 재고 되돌리기 |
| 에이전트 | `app/agents/` | 상담 에이전트, 도구, 프롬프트 | - |
| 데이터 접근 | `app/db/` | SQL 실행 | TODO 1 주문 상태 바꾸기 |
| 공용 | `app/core/` | 설정, 앱이 켜질 때 한 번 만드는 모델과 에이전트 | - |

위 계층은 아래 계층을 부르고, 아래 계층은 위 계층을 부르지 않습니다. SQL 이 `app/db/` 에 모여 있어, 상품을 읽는 함수 하나를 상품 목록 API 와 상담 에이전트가 함께 씁니다. `app/core/deps.py` 는 앱이 켜질 때 에이전트를 만드는 곳이라 예외로 `app/agents/` 를 가져옵니다.

```text
day16_03_layered_service/
├── app/
│   ├── main.py          # 앱 만들기, 라우터 등록
│   ├── api/             # 실습 02 의 routers/ 자리. 라우터마다 파일 하나
│   │   ├── schemas.py   # 요청 스키마와 응답 스키마
│   │   └── deps.py      # 요청마다 실행: DB 연결, 로그인 확인
│   ├── services/        # auth, product, order, chat
│   ├── agents/          # 상담 에이전트, 도구, 프롬프트
│   ├── db/              # 연결, users, products, orders 의 SQL
│   └── core/
│       ├── config.py    # 설정, .env 찾기
│       └── deps.py      # 앱이 켜질 때 한 번 실행: 설정, 모델, 에이전트
├── front/app.py         # Streamlit 화면
├── docs/                # API 명세(api-spec.html, api-spec.md)와 그림
├── shop.db              # 회원, 상품, 주문이 든 SQLite DB
└── requests.http        # 보낼 요청
```

## 02. 실행

저장소 맨 위 `.env` 에 `UPSTAGE_API_KEY` 가 있어야 서버가 켜집니다. 실습 02 의 서버를 `Ctrl+C` 로 끄고, 터미널 두 개에서 이 폴더(`내작업/day16_FastAPI_Layered/day16_03_layered_service`)로 옮겨 하나씩 켭니다.

```bash
uv run uvicorn app.main:app          # API. 자동 문서는 http://127.0.0.1:8000/docs
uv run streamlit run front/app.py    # 화면. http://localhost:8501
```

| 연습용 아이디 | 비밀번호 | 역할 |
|---|---|---|
| `hong` | `hong1234` | 고객. 주문이 있음 |
| `park` | `park1234` | 고객. 주문이 없음 |
| `admin` | `admin1234` | 관리자 |

- 요청은 VS Code 확장 **REST Client** 를 설치하고 `requests.http` 에서 **Send Request** 를 눌러 보냅니다. 로그인 요청을 먼저 보내면 받은 토큰이 아래 요청에 들어갑니다
- `shop.db` 를 처음으로 되돌리려면 서버를 끄고, 저장소의 `day16_FastAPI_Layered/day16_03_layered_service/shop.db` 로 덮어씁니다

## 03. TODO 주문 취소 만들기

내 주문을 취소하고 재고를 되돌리는 기능입니다. 먼저 `docs/api-spec.html` 을 브라우저로 열어 "내 주문 취소하기"의 명세를 보고, 아래 계층부터 만듭니다. 필요한 import 와 SQL 은 적혀 있습니다. `pass` 를 지우고 그 자리부터 직접 입력합니다.

### TODO 1 데이터 접근 계층

**목표:** `app/db/order_store.py` 의 `cancel_order` 에서 주문 상태를 취소로 바꿉니다.

- [ ] 주석의 SQL 을 실행하고 바뀐 주문 한 건을 돌려주기. SQL 의 `user_number` 조건은 다른 회원의 주문을, `status` 조건은 이미 취소한 주문을 제외합니다

### TODO 2 서비스 계층

**목표:** `app/services/order_service.py` 의 `cancel_order` 에서 상태 바꾸기와 재고 되돌리기를 트랜잭션 하나로 묶습니다.

- [ ] `with connection:` 안에서 주문을 취소하고 재고 되돌리기. 처리하다 오류가 나면 둘 다 되돌아갑니다. 위의 `place_order` 와 같은 구조입니다

### TODO 3 API 계층

**목표:** 명세대로 `app/api/orders.py` 에 `POST /orders/{order_number}/cancel` 을 만들고, 취소할 수 없는 주문은 404 로 답합니다.

- [ ] `cancel_order` 위에 데코레이터를 적고 본문 채우기
- [ ] 서버를 다시 켜고 `requests.http` 에서 고객 로그인 요청 보내기
- [ ] 7번 상품의 재고를 본 뒤 5번 주문을 취소하면 200 이고, 재고가 2개 늘어난 것 보기
- [ ] 같은 주문을 한 번 더 취소하거나 다른 회원의 2번 주문을 취소하면 404 인 것 보기

첫 취소부터 404 이면 응답의 `detail` 을 봅니다. `Not Found` 이면 TODO 3 의 데코레이터를, 아니면 TODO 1, 2 에 `pass` 가 남았거나 `return` 이 빠졌는지, 로그인한 계정이 `hong` 인지 확인합니다.

### TODO 4 화면

**목표:** `front/app.py` 의 `show_order` 에 취소 버튼을 만듭니다.

- [ ] 상태가 주문인 줄에만 버튼을 보이고, 누르면 취소 API 에 요청 보내기
- [ ] 브라우저를 새로 고치고 `hong` 으로 로그인해, 상품을 주문하고 **내 주문** 에서 취소하기
- [ ] 상태가 취소로 바뀌고 재고가 되돌아온 것 보기

## 04. 확인할 것

- [ ] SQL 은 `app/db/` 에만, 상태 코드는 `app/api/` 에만 있습니다
- [ ] 내 주문을 취소하면 재고가 되돌아오고, 같은 주문을 두 번 취소할 수 없습니다

## 데이터 출처

상품 60개와 사진은 실습 02 와 같은 [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)(Amazon.com 제공, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))입니다. 상품 이름은 짧은 한국어로 고쳤습니다. 만든 사람은 실습 02 의 README 에 적었습니다. 재고와 회원, 주문은 연습용으로 지어낸 값입니다.
