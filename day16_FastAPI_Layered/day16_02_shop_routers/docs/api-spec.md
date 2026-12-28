# 쇼핑몰 API 명세

같은 내용을 라우터별 카드로 보려면 `api-spec.html` 을 브라우저로 엽니다.

## 공통 규칙

- 서버 주소는 `http://127.0.0.1:8000` 이고, 요청 본문과 응답은 JSON 입니다. 사진만 JPG 파일로 보냅니다
- 로그인이 필요한 요청은 `POST /login` 으로 받은 토큰을 헤더 `Authorization: Bearer 토큰` 에 넣어 보냅니다. 토큰은 1시간 뒤 만료됩니다
- API 키는 로그인한 뒤 `POST /api-keys` 로 발급받아 헤더 `X-API-Key` 에 넣어 보냅니다. 다시 발급하면 앞의 키는 쓸 수 없습니다
- 회원의 역할은 고객(`customer`)과 관리자(`admin`)입니다
- 오류 응답의 `detail` 에는 이유가 들어 있습니다

## 로그인 `routers/auth.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/login` | 로그인하고 토큰 받기 | 누구나 | 본문: `login_id`(1~20자), `password`(1~50자) | `token` | 200 성공<br>401 아이디 또는 비밀번호가 틀림<br>422 값이 비었거나 너무 긺 |
| GET | `/me` | 내 정보 보기 | 로그인한 회원 | 헤더: 토큰 | `login_id`, `name`, `role` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨 |

## API 키 `routers/keys.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/api-keys` | API 키 발급하기 | 로그인한 회원 | 헤더: 토큰 | `api_key` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨 |
| GET | `/api-keys/me` | API 키의 주인 보기 | API 키가 있는 프로그램 | 헤더: `X-API-Key` | `login_id`, `name`, `role` | 200 성공<br>401 API 키가 없거나 틀림 |

## 상품 `routers/products.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/products` | 상품 목록 한 쪽 보기 | 누구나 | 쿼리: `page`(기본 1, 1~10000), `size`(기본 8, 1~40) | `items`(`product_number`, `name`, `category`, `image_url`), `page`, `size`, `total`, `total_pages` | 200 성공. 마지막 쪽을 넘기면 `items` 가 빈 목록<br>422 `page` 나 `size` 가 범위를 벗어남 |
| GET | `/products/{product_number}` | 상품 하나 보기 | 누구나 | 경로: `product_number` | `product_number`, `name`, `category`, `image_url` | 200 성공<br>404 없는 상품<br>422 번호가 숫자가 아님 |

## 분류 `routers/categories.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/categories/{category}/products` | 한 분류의 상품 목록 한 쪽 보기 | 누구나 | 경로: `category`(의자, 소파, 조명, 화분), 쿼리: `page`(기본 1, 1~10000), `size`(기본 8, 1~40) | `items`(`product_number`, `name`, `category`, `image_url`), `page`, `size`, `total`, `total_pages` | 200 성공. 없는 분류이면 `items` 가 빈 목록<br>422 `page` 나 `size` 가 범위를 벗어남 |

## 후기 게시판 `routers/posts.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/posts` | 후기 목록 한 쪽 보기. 번호가 큰 글부터 보냄 **(TODO 1)** | 누구나 | 쿼리: `page`(기본 1, 1~10000), `size`(기본 10, 1~50) | `items`(`post_number`, `product`, `rating`, 본문의 앞 40자 `preview`), `page`, `size`, `total`, `total_pages` | 200 성공. 마지막 쪽을 넘기면 `items` 가 빈 목록<br>422 `page` 나 `size` 가 범위를 벗어남 |
| GET | `/posts/{post_number}` | 후기 한 건의 본문 전체 보기 **(TODO 2)** | 누구나 | 경로: `post_number` | `post_number`, `product`, `rating`, `content` | 200 성공<br>404 없는 후기<br>422 번호가 숫자가 아님 |

## 관리자 `routers/admin.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| PATCH | `/admin/products/{product_number}` | 상품 이름 고치기 | 관리자 | 헤더: 토큰, 경로: `product_number`, 본문: `name`(한 글자 이상) | 고친 상품. `product_number`, `name`, `category`, `image_url` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>403 관리자가 아님<br>404 없는 상품<br>422 이름이 비었거나 번호가 숫자가 아님 |
| DELETE | `/admin/posts/{post_number}` | 후기 지우기 | 관리자 | 헤더: 토큰, 경로: `post_number` | 지운 후기. `post_number`, `product`, `rating`, `content` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>403 관리자가 아님<br>404 없는 후기<br>422 번호가 숫자가 아님 |

## 상품 사진 `main.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/images/{image_file}` | 상품 사진 받기. 응답의 `image_url` 에 적힌 주소 | 누구나 | 경로: 사진 파일 이름 | JPG 사진 | 200 성공<br>404 없는 사진 |
