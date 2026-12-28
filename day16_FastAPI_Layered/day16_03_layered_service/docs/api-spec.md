# 계층으로 나눈 쇼핑몰 서비스 API 명세

같은 내용을 라우터별 카드로 보려면 `api-spec.html` 을 브라우저로 엽니다.

## 공통 규칙

- 서버 주소는 `http://127.0.0.1:8000` 이고, 요청 본문과 응답은 JSON 입니다. 사진만 JPG 파일로 보냅니다
- 로그인이 필요한 요청은 `POST /login` 으로 받은 토큰을 헤더 `Authorization: Bearer 토큰` 에 넣어 보냅니다. 토큰은 1시간 뒤 만료됩니다
- 회원의 역할은 고객(`customer`)과 관리자(`admin`)입니다. 가입한 회원은 모두 고객입니다
- 오류 응답의 `detail` 에는 이유가 들어 있습니다

## 회원 `app/api/auth.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/signup` | 회원 가입 | 누구나 | 본문: `login_id`(영문 소문자와 숫자 3~20자), `password`(8~50자), `name`(20자까지, 공백만 있으면 안 됨) | `login_id`, `name`, `role` | 200 성공<br>409 이미 있는 아이디<br>422 값이 비었거나 형식이 틀림 |
| POST | `/login` | 로그인하고 토큰 받기 | 누구나 | 본문: `login_id`, `password` | `token` | 200 성공<br>401 아이디 또는 비밀번호가 틀림<br>422 값이 비었음 |
| GET | `/me` | 내 정보 보기 | 로그인한 회원 | 헤더: 토큰 | `login_id`, `name`, `role` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨 |

## 상품 `app/api/products.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/products` | 한 분류의 상품 목록 한 쪽 보기. 한 쪽에 6개 | 누구나 | 쿼리: `category`(의자, 소파, 조명, 화분), `page`(기본 1, 1~1000) | `items`(`product_number`, `name`, `category`, `stock`, `image_url`), `page`, `total`, `total_pages` | 200 성공. 마지막 쪽을 넘기면 `items` 가 빈 목록<br>422 분류가 없거나 틀림, `page` 가 범위를 벗어남 |
| GET | `/products/{product_number}` | 상품 하나 보기 | 누구나 | 경로: `product_number` | `product_number`, `name`, `category`, `stock`, `image_url` | 200 성공<br>404 없는 상품<br>422 번호가 숫자가 아님 |

## 주문 `app/api/orders.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/orders` | 내 주문 목록 보기 | 로그인한 회원 | 헤더: 토큰 | 목록. `order_number`, `product_name`, `quantity`, `status`(주문 또는 취소), `created_at` | 200 성공. 주문이 없으면 빈 목록<br>401 토큰이 없거나 틀리거나 만료됨 |
| POST | `/orders` | 주문하기. 재고가 줄어듦 | 로그인한 회원 | 헤더: 토큰, 본문: `product_number`, `quantity`(1~10) | `order_number`, `product_name`, `quantity`, `status`, `created_at` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 상품<br>409 재고가 모자람<br>422 수량이 범위를 벗어남 |
| POST | `/orders/{order_number}/cancel` | 내 주문 취소하기. 재고가 되돌아옴 **(TODO 1~3)** | 로그인한 회원 | 헤더: 토큰, 경로: `order_number` | `order_number`, `status` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 주문, 다른 회원의 주문, 이미 취소한 주문<br>422 번호가 숫자가 아님 |

## 관리자 `app/api/admin.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/admin/products/{product_number}/stock` | 재고 채우기 | 관리자 | 헤더: 토큰, 경로: `product_number`, 본문: `quantity`(1~100) | 바뀐 상품. `product_number`, `name`, `category`, `stock`, `image_url` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>403 관리자가 아님<br>404 없는 상품<br>422 수량이 범위를 벗어남 |

## 상담 `app/api/chat.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/chat` | 상담 에이전트에게 질문하기 | 로그인한 회원 | 헤더: 토큰, 본문: `question`(1~200자) | `answer` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>422 질문이 비었거나 공백만 있음, 200자를 넘음 |

## 서비스 상태 `app/api/health.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/health` | 서비스가 켜져 있는지 보기 | 누구나 | - | `status` | 200 서비스가 켜져 있음 |

## 상품 사진 `app/main.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/images/{image_file}` | 상품 사진 받기. 응답의 `image_url` 에 적힌 주소 | 누구나 | 경로: 사진 파일 이름 | JPG 사진 | 200 성공<br>404 없는 사진 |
