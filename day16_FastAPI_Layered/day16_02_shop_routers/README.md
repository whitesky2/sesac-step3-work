# 16일차 실습 02 쇼핑몰 API 와 routers

실습 01 에서 배운 것으로 쇼핑몰 API 를 만듭니다. 실제 서비스처럼 주소 묶음마다 `APIRouter` 를 만들어 파일을 나눕니다. Upstage API 키는 쓰지 않습니다.

## 01. 파일 안내

```text
day16_02_shop_routers/
├── main.py             앱 만들기, APIRouter 등록
├── routers/
│   ├── auth.py         /login, /me
│   ├── keys.py         /api-keys
│   ├── products.py     /products
│   ├── categories.py   /categories
│   ├── posts.py        /posts
│   └── admin.py        /admin (관리자로 로그인해야 함)
├── schemas.py          요청 스키마와 응답 스키마
├── deps.py             의존성: DB 연결, 회원 확인, 관리자 확인, API 키 확인
├── db.py               DB 연결(제공 파일, 고치지 않음)
├── shop.db             SQLite DB(상품 60개, 후기 40건, 연습용 계정 5개)
├── images/             상품 사진 60장
├── docs/               교재(shop_api.md)와 그림, API 명세(api-spec.html, api-spec.md)
└── requests.http       보낼 요청
```

| 단계 | 코드 | 배우는 것 | 교재 | TODO |
|---|---|---|---|---|
| 1 | `main.py`, `routers/` | `APIRouter` 선언하고 등록하기, 묶음 전체에 의존성 붙이기 | [1단계](docs/shop_api.md#1단계-주소-묶음별-파일-분리) | 1, 2 |
| 2 | `routers/products.py`, `posts.py`, `categories.py` | 페이지네이션, 상품 사진 보내기 | [2단계](docs/shop_api.md#2단계-페이지네이션과-상품-사진) | - |

## 02. 실행

실습 01 의 서버를 `Ctrl+C` 로 끈 뒤 같은 터미널에서 이 폴더로 옮겨 서버를 켭니다.

```bash
cd ../day16_02_shop_routers
uv run uvicorn main:app
```

새 터미널에서 시작하면 `cd 내작업/day16_FastAPI_Layered/day16_02_shop_routers` 로 옮깁니다. 교재 `docs/shop_api.md` 의 1단계를 읽고 예시를 실행한 뒤 아래 TODO 를 합니다. TODO 를 마치면 교재 2단계로 넘어갑니다. 이 폴더의 요청은 이 폴더의 `requests.http` 에서 보냅니다.

### 로그인 토큰과 API 키 확인하기

연습용 계정은 고객 `hong` / `hong1234`, 관리자 `admin` / `admin1234` 입니다.

| 구분 | 로그인 토큰 | API 키 |
|---|---|---|
| 쓰는 때 | 로그인한 사람이 요청을 보낼 때 | 프로그램이 로그인하지 않고 요청을 보낼 때 |
| 받는 방법 | `POST /login` 에 아이디와 비밀번호 보내기 | 로그인한 뒤 `POST /api-keys` 보내기 |
| 보내는 헤더 | `Authorization: Bearer 토큰` | `X-API-Key: 키` |
| 쓸 수 있는 기간 | 1시간 | 다시 발급할 때까지 |
| 테이블 | `sessions` | `api_keys` |

- [ ] `고객 로그인` 요청을 보내 응답에 `token` 이 오는지 보기
- [ ] `받은 토큰으로 내 정보 보기` 는 200 과 홍길동, `토큰 없이 내 정보 보기` 는 401 인지 보기. 받은 토큰은 `requests.http` 가 자동으로 넣습니다
- [ ] `API 키 발급하기` 요청을 보내 `api_key` 를 받고, 그 키로 `키의 주인 보기` 가 200 인지 보기
- [ ] `관리자 로그인` 요청을 보낸 뒤, 상품 이름 고치기가 고객의 토큰으로는 403, 관리자의 토큰으로는 200 인지 보기

## 03. TODO 후기 라우터 만들기

로그인, API 키, 상품, 분류, 관리자 라우터는 완성되어 있습니다. `docs/api-spec.html` 을 브라우저로 열어 후기 게시판의 명세를 보고, 명세대로 후기 라우터를 직접 만듭니다. SQL 과 함수 본문은 채워져 있으니 아래 세 곳만 작성합니다.

| 순서 | 상품 라우터의 예 | 후기 라우터에서 작성할 곳 |
|---|---|---|
| ① 선언 | `router = APIRouter(prefix="/products", tags=["상품"])` | `routers/posts.py` 의 `router = ...` |
| ② 데코레이터 | `@router.get("")`, `@router.get("/{product_number}")` | `read_posts` 와 `read_post` 함수 위 |
| ③ 등록 | `app.include_router(products.router)` | `main.py` 의 TODO 1 아래 |

코드를 고친 뒤에는 서버를 `Ctrl+C` 로 끄고 다시 켭니다.

### TODO 1 라우터를 만들어 후기 목록 연결하기

**목표:** `GET /posts` 를 보내면 후기 목록이 한 쪽씩 나옵니다.

- [ ] `requests.http` 의 TODO 1-1 요청을 보내 404 인지 보기. 후기 라우터가 아직 앱에 없기 때문입니다
- [ ] `routers/posts.py` 의 `router = ...` 에서 `...` 을 지우고 `APIRouter` 선언하기. `prefix` 는 `/posts`, `tags` 는 `후기 게시판`
- [ ] `read_posts` 위에 데코레이터 적기
- [ ] `main.py` 에서 `posts` 를 import 하고 라우터 등록하기
- [ ] 서버를 다시 켜고 TODO 1 요청을 차례로 보내, 첫 쪽과 둘째 쪽의 글이 다르고 `page=0` 은 422 인지 보기
- [ ] `/docs` 에 `후기 게시판` 묶음이 생겼는지 보기

### TODO 2 후기 상세 연결하기

**목표:** `GET /posts/39` 를 보내면 39번 후기의 본문 전체가 나옵니다.

- [ ] `read_post` 위에 데코레이터 적기. `prefix` 가 붙이는 `/posts` 는 빼고 적습니다
- [ ] 서버를 다시 켜고 TODO 2 요청을 차례로 보내, 39번은 200, 없는 999번은 404 인지 보기

404 는 두 경우에 나옵니다. 응답이 `Not Found` 이면 연결된 주소가 없는 것이니 데코레이터와 등록을 봅니다. `999번 글을 찾을 수 없습니다.` 이면 함수까지 실행된 것입니다.

`shop.db` 를 처음 상태로 되돌리려면 서버를 끄고, 저장소 맨 위의 원본 폴더 `day16_FastAPI_Layered/day16_02_shop_routers/` 에 있는 `shop.db` 를 `내작업/` 의 같은 폴더에 덮어씁니다.

## 04. 실습 03 으로 넘어가기

서버를 끄고 `day16_03_layered_service` 폴더로 넘어갑니다. 같은 쇼핑몰을 하는 일에 따라 계층으로 나누고 회원 가입, 주문, 상담 에이전트, Streamlit 화면을 더한 서비스입니다.

| 이 폴더 | `day16_03_layered_service` |
|---|---|
| `main.py` | `app/main.py` |
| `routers/`, `schemas.py` | `app/api/` |
| `deps.py` 의 DB 연결, 회원과 관리자 확인 | `app/api/deps.py` |
| 엔드포인트 함수 안의 SQL | `app/db/` (데이터 접근 계층) |
| 없음 | `app/services/` (서비스 계층), `app/agents/` (에이전트 계층), `front/` (화면) |

## 05. 데이터 출처

- 상품 60개와 사진(`shop.db` 의 `products` 테이블, `images/`): [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html) 에서 가구, 조명, 화분을 골랐습니다. 상품 정보와 사진은 Amazon.com 이 제공했고, 데이터 셋은 Matthieu Guillaumin, Thomas Dideriksen, Kenan Deng, Himanshu Arora(Amazon.com), Jasmine Collins, Jitendra Malik(UC Berkeley)이 만들었습니다. 라이선스는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 입니다. 상품 이름은 짧은 한국어로 고쳤고, 원본에 가격이 없어 가격은 넣지 않았습니다.
- 후기 40건(`shop.db` 의 `posts` 테이블): Step2 의 13일차에 쓴 쿠팡 상품 후기에서 골랐습니다. 작성자 정보는 없습니다. 후기의 권리는 쿠팡과 작성자에게 있으므로 수업 실습에만 씁니다.
