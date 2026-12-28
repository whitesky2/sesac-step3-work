# 1단계 첫 API: 주소로 값을 받아 DB 에서 찾기

코드 파일: `01_first_app.py`

이 단계를 마치면 주소에 함수를 연결하고, 주소에 담긴 값으로 DB 에서 책을 찾아 JSON 으로 답하는 서버를 만들 수 있습니다.

## 01. 다른 프로그램이 부를 수 있는 함수

지금까지 만든 함수는 같은 파이썬 코드 안에서 호출했습니다. 화면, 휴대폰 앱, 다른 서비스에서 함수를 사용하려면 주소로 요청을 받는 서버가 필요합니다. FastAPI 를 사용하면 파이썬 함수로 요청을 받고 응답하는 API 를 만들 수 있습니다.

## 02. 요청과 응답

### 요청과 함수 연결하기

<img src="../images/stage1.webp" width="720" alt="브라우저가 GET /categories 를 보내면 FastAPI 앱이 read_categories 함수를 실행해 200 과 분야 목록 JSON 으로 답하는 그림">

FastAPI 앱은 요청의 **메서드와 엔드포인트**가 맞는 함수를 찾아 실행하고, 함수가 돌려준 값을 JSON 응답으로 보냅니다.

| 말 | 뜻 | 이 단계의 예 |
|---|---|---|
| HTTP 메서드 | 무엇을 하려는 요청인지 | `GET`(읽기) |
| 엔드포인트 | 요청을 보내는 서버 안의 주소 | `/categories` |
| 상태 코드 | 요청이 어떻게 끝났는지 알려 주는 번호 | `200`(성공), `404`(없음) |
| 응답 본문 | 돌려받은 데이터 | 분야 목록 JSON |

주로 쓰는 HTTP 메서드는 다음과 같습니다. 주소가 같아도 메서드가 다르면 다른 함수가 실행됩니다.

| 메서드 | 하는 일 | 예 | 데코레이터 |
|---|---|---|---|
| `GET` | 읽기 | 책 목록 보기 | `@app.get` |
| `POST` | 새로 만들기, 처리 | 주문하기, 챗봇에 질문하기 | `@app.post` |
| `PUT` | 전체 바꾸기 | 배송지 전체를 새 값으로 바꾸기 | `@app.put` |
| `PATCH` | 일부 고치기 | 상품 이름만 고치기 | `@app.patch` |
| `DELETE` | 지우기 | 후기 지우기 | `@app.delete` |

이 단계는 `GET`, 2단계는 `POST`, 실습 02 는 `PATCH` 와 `DELETE` 도 씁니다.

### 주소로 값 받기

"12번 책", "2만 원 이하인 책"처럼 요청마다 다른 답을 하려면 요청에서 값을 받아야 합니다. GET 요청은 그 값을 주소에 담습니다.

<img src="../images/stage1_values.webp" width="720" alt="주소 /books/12/reviews?min_rating=4 에서 12 는 경로 매개변수, min_rating=4 는 쿼리 스트링이고 각각 함수의 인자로 들어가는 그림">

| 방법 | 쓰는 때 | 주소 예 | 실제 서비스의 예 |
|---|---|---|---|
| 경로 매개변수 | 하나를 정확히 가리킬 때 | `/books/12` | 상품 상세, 주문 상세 |
| 쿼리 스트링 | 목록을 찾거나 거를 때 | `/books?keyword=엑셀&max_price=20000` | 검색어, 가격 범위, 정렬 |
| 둘을 함께 | 하나를 가리키고 그 안에서 거를 때 | `/books/12/reviews?min_rating=4` | 한 상품의 별점 4점 이상 후기 |

쿼리 스트링은 `?` 뒤에 `이름=값` 으로 쓰고, 여러 개면 `&` 로 잇습니다.

### 이 단계에서 읽는 SQLite DB

서버를 켜면 실습 폴더에 `bookstore.db` 파일이 생깁니다. 책 60권과 주문, 후기, 공지가 들어 있습니다.

| 테이블 | 이 단계에서 읽는 열 |
|---|---|
| `books` | `book_number`, `title`, `category`, `price` |
| `reviews` | `review_number`, `book_number`, `rating`, `comment` |
| `notices` | `notice_number`, `title`, `content` |
| `orders` | `order_number`, `customer_number`, `book_number`, `status` |

## 03. 예시 코드 읽기

```python
@app.get("/categories")
def read_categories():
    connection = open_connection()
    categories = connection.execute("SELECT DISTINCT category FROM books ORDER BY category").fetchall()
    connection.close()
    return categories
```

- `@app.get("/categories")` 는 "GET 메서드로 `/categories` 에 온 요청은 바로 아래 함수가 맡는다"는 연결입니다. 요청이 오면 FastAPI 가 함수를 실행합니다
- DB 는 연결 열기, SQL 실행, 연결 닫기 순서로 씁니다. 여러 행은 `fetchall()`, 한 행은 `fetchone()` 으로 읽습니다
- 이 실습의 `open_connection()` 으로 읽은 행은 딕셔너리입니다. 리스트와 딕셔너리를 돌려주면 FastAPI 가 JSON 으로 바꿉니다

```python
@app.get("/books/{book_number}")
def read_book(book_number: int):
    ...
    if book is None:
        raise HTTPException(status_code=404, detail=f"{book_number}번 책을 찾을 수 없습니다.")
    return book
```

- 경로의 `{book_number}` 와 인자 `book_number` 의 이름이 같아야 값이 들어옵니다
- `int` 로 적으면 FastAPI 가 정수인지 검사하고 정수로 바꿔 넣습니다. 정수가 아니면 함수를 실행하지 않고 422 로 답합니다
- 그 번호의 책이 없으면 `fetchone()` 이 `None` 을 돌려줍니다. 이때 내 코드가 `HTTPException` 으로 404 를 보냅니다

```python
@app.get("/books")
def search_books(keyword: str = "", max_price: int = 100000):
```

- 경로에 없는 이름 `keyword`, `max_price` 는 쿼리 스트링에서 받습니다
- 기본값이 있으면 보내지 않아도 됩니다. `/books` 만 보내면 기본값으로 찾아 60권이 모두 나옵니다

## 04. 예시 실행하기

```bash
uv run uvicorn 01_first_app:app
```

- [ ] 브라우저로 http://127.0.0.1:8000/ 와 http://127.0.0.1:8000/categories 를 열어 JSON 보기
- [ ] 자동 문서 http://127.0.0.1:8000/docs 를 열어 `GET /categories` 에서 **Try it out** 과 **Execute** 를 누르고, 상태 코드 200 과 응답 본문 보기
- [ ] 요청 옆의 설명 "Read Categories" 는 함수 이름에서, 펼쳤을 때의 "책의 분야 목록을 돌려줍니다." 는 독스트링에서 온 것 보기

이제부터는 `requests.http` 의 1단계 요청을 보내고, 주소의 값을 바꿔 다시 보냅니다.

- [ ] 예시 3: `/books/12`, `/books/abc`, `/books/999` 의 응답 비교하기

| 요청 | 상태 코드 | 이유 |
|---|---|---|
| `/books/12` | 200 | 12번 책이 있습니다 |
| `/books/abc` | 422 | 정수가 아닙니다. 함수를 실행하지 않습니다 |
| `/books/999` | 404 | 정수는 맞지만 그런 책이 없습니다 |

- [ ] 예시 4: `/books` 는 60권, `/books?keyword=엑셀` 은 네 권, `/books?keyword=엑셀&max_price=20000` 은 세 권이 나오는 것 보기
- [ ] 예시 5: `/books/12/reviews` 와 `/books/12/reviews?min_rating=4` 를 보내 후기가 두 건에서 한 건으로 줄어드는 것 보기

## 05. 직접 하기

함수 이름은 적혀 있습니다. 함수 위에 데코레이터를 적고, `pass` 를 지우고 본문을 채웁니다. 데코레이터가 없으면 그 주소로 보낸 요청에 404 가 나오고, 데코레이터만 적고 본문을 채우지 않으면 `null` 이 나옵니다.

SQL 의 값 자리는 `?` 로 두고 값은 따로 넘깁니다. 열은 02절 표에 있는 것만 읽습니다.

- [ ] TODO 1: `read_notices` 를 채워 `/notices` 에 공지 두 건이 나오는 것 보기
- [ ] TODO 2: `read_order` 를 채워 `/orders/501` 에 주문 한 건이 나오는 것 보기
- [ ] 서버를 다시 켜고 `/orders/999` 를 보내 상태 코드 200 과 본문 `null` 이 나오는 것 보기. 없는 주문인데 성공으로 답했습니다
- [ ] TODO 3: 없는 번호에 404 와 `"999번 주문을 찾을 수 없습니다."` 로 답하게 고치기
- [ ] TODO 4: `search_orders` 의 괄호 안에 인자 `status` 를 더하고 본문을 채워 `/orders` 는 두 건, `/orders?status=배송 완료` 는 한 건이 나오는 것 보기

<details>
<summary><b>참고자료: SQL 에 값을 ? 로 넘기는 이유</b> (눌러서 펼치기)</summary>

`f"... WHERE book_number = {값}"` 처럼 글자로 이어 붙이면, 사용자가 보낸 값이 SQL 명령의 일부로 실행될 수 있습니다. 이 공격을 SQL 인젝션이라고 합니다. `?` 로 두고 `(값,)` 을 따로 넘기면 DB 가 값으로만 다룹니다. 값이 하나여도 튜플이므로 쉼표를 붙입니다.

</details>

<details>
<summary><b>참고자료: 잘 안될 때</b> (눌러서 펼치기)</summary>

| 보이는 것 | 이유 | 할 일 |
|---|---|---|
| `{"detail":"Not Found"}` | 그 주소에 연결된 함수가 없습니다 | 주소의 철자를 보고, 코드를 고친 뒤 서버를 다시 켰는지 확인합니다 |
| `Internal Server Error`(500) | 함수가 실행되다 오류로 멈췄습니다 | 서버 터미널의 마지막 오류 줄을 봅니다 |
| 응답이 `null` 입니다 | 함수가 돌려준 값이 없습니다 | 본문에 `pass` 가 남아 있는지, `return` 을 적었는지 봅니다 |
| `address already in use` | 앞에서 켠 서버가 아직 켜져 있습니다 | 그 터미널에서 `Ctrl+C` 를 누릅니다 |
| `Error loading ASGI app` | 파일을 찾지 못했거나 앱을 불러오는 중 오류가 났습니다 | 터미널의 현재 폴더가 `day16_01_fastapi_basics` 인지, 명령의 파일 이름이 맞는지 봅니다 |

</details>
