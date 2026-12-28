# 2단계 요청 스키마와 응답 스키마

코드 파일: `02_schemas.py`

이 단계를 마치면 POST 로 받은 데이터를 DB 에 저장하고, 잘못된 값은 막고, 내보낼 값만 골라 답할 수 있습니다.

## 01. 본문으로 받는 값과 내보내는 값

주문처럼 새 데이터를 보낼 때는 값이 여러 개라 주소에 담기 어렵습니다. 그래서 요청 **본문**에 JSON 을 담아 POST 로 보냅니다. 서버는 받는 값과 내보내는 값을 모두 확인해야 합니다.

- 클라이언트가 수량을 `"한 권"` 이나 `0` 으로 보낼 수 있습니다
- 서버가 가진 값 중에는 고객에게 보이면 안 되는 값이 있습니다. 이 서점에서는 책을 사 온 가격 `cost` 를 응답에서 빼야 합니다

## 02. 요청 스키마와 응답 스키마

<img src="../images/stage2.webp" width="720" alt="요청 본문을 요청 스키마로 검사한 뒤 함수를 실행하고, 저장한 주문에서 응답 스키마에 있는 값만 응답으로 보내는 그림">

**스키마**는 주고받는 JSON 에 어떤 값을 어떤 종류로 담을지 정한 규칙입니다. 요청 스키마는 들어오는 값을 검사하고, 응답 스키마는 나가는 값을 정합니다.

| 스키마 | 쓰는 요청 | 이유 |
|---|---|---|
| 요청 스키마 | `POST`, `PUT`, `PATCH` | 본문에 데이터를 담습니다. `GET` 은 보통 본문이 없어 주소로 값을 받습니다 |
| 응답 스키마 | `GET` 을 포함해 JSON 으로 답하는 모든 요청 | 어떤 요청이든 나가는 값은 정할 수 있습니다 |

1단계의 `GET` 은 처음이라 응답 스키마를 생략했습니다. 실습 02 의 `GET /products` 에는 응답 스키마 `ProductPage` 를 씁니다.

### 응답 스키마를 쓰면 좋은 점

- **보내면 안 되는 값을 막습니다.** 스키마에 없는 값은 응답에서 빠집니다. 원가나 비밀번호가 실수로 나가지 않습니다
- **잘못된 데이터를 막습니다.** 스키마에 맞출 수 없는 값이면 500 으로 답합니다. 잘못된 값을 200 으로 보내지 않습니다
- **문서가 저절로 생깁니다.** `/docs` 에 응답 형식이 나와, 화면을 만드는 사람이 코드를 보지 않고도 받을 값을 압니다

## 03. 예시 코드 읽기

```python
class OrderRequest(BaseModel):
    book_number: int
    quantity: int = Field(ge=1, le=10)
    memo: str = ""
```

- `ge=1` 은 1 이상(greater than or equal), `le=10` 은 10 이하(less than or equal)입니다
- 기본값이 없는 `book_number`, `quantity` 는 꼭 보내야 하고, 기본값이 있는 `memo` 는 보내지 않아도 됩니다

```python
@app.post("/orders")
def create_order(order: OrderRequest) -> OrderResponse:
```

- 인자의 형식이 스키마이면 FastAPI 가 요청 본문을 검사해 `order` 에 넣습니다. 값은 `order.quantity` 처럼 꺼냅니다
- `-> OrderResponse` 는 이 스키마에 맞춰 답한다는 뜻입니다. 저장한 주문의 `total_cost` 는 `OrderResponse` 에 없으므로 응답에 나가지 않습니다

```python
saved = connection.execute("INSERT INTO orders (...) VALUES (?, ?, ?, ?, ?) RETURNING *", (...)).fetchone()
connection.commit()
```

- `RETURNING *` 는 방금 저장한 행을 돌려줍니다. 주문 번호는 DB 가 정하므로 이 행에서 읽습니다
- `commit()` 을 해야 DB 파일에 저장됩니다

## 04. 예시 실행하기

`uv run uvicorn 02_schemas:app` 으로 서버를 켭니다.

- [ ] 자동 문서 http://127.0.0.1:8000/docs 의 `POST /orders` 에서 **Try it out** 을 누르고, 요청 본문에 `{"book_number": 12, "quantity": 1}` 을 적어 **Execute** 누르기. 주문 번호 504 와 금액 24000 이 나옵니다. DB 에 저장된 마지막 주문이 503번이라 다음 번호가 나옵니다

<img src="../images/docs_post.webp" width="600" alt="자동 문서의 POST /orders 에 요청 본문을 적어 보내고 상태 코드 200 과 주문 번호, 금액을 보는 화면">

- [ ] 같은 화면 아래 **Responses** 의 응답 예시에 `order_number` 와 `total_price` 가 있는 것 보기. 응답 스키마로 만든 예시입니다
- [ ] 서버를 껐다가 다시 켜고 `requests.http` 의 2단계 주문하기를 보내 앞 주문의 다음 번호(505번)가 나오는 것 보기. 주문이 DB 파일에 저장되어 서버를 꺼도 남습니다
- [ ] 수량이 숫자가 아닌 주문을 보내 422 보기. `loc` 은 오류가 난 위치, `type` 은 오류의 종류입니다

```text
422 Unprocessable Entity
{"detail": [{"type": "int_parsing", "loc": ["body", "quantity"], ...}]}
```

- [ ] `quantity` 를 `0` 으로 바꿔 보내 `type` 이 `greater_than_equal` 로 바뀐 것 보기
- [ ] 서버 터미널에서 `create_order 를 실행합니다` 가 422 일 때는 나오지 않은 것 보기. 요청 스키마에 맞지 않으면 함수가 실행되지 않습니다

## 05. 직접 하기

- [ ] TODO 5: 후기 요청 스키마 `ReviewRequest` 의 필드 채우기. 글자 수의 최솟값은 `Field(min_length=1)` 로 정합니다
- [ ] TODO 6: `create_review` 를 채워 `reviews` 테이블의 `book_number`, `rating`, `comment` 열에 저장하기. 첫 후기 번호는 4 입니다
- [ ] `requests.http` 에 후기 요청을 추가해 별점 5 는 200, 별점 6 과 빈 후기는 422 인지 보기

<details>
<summary><b>참고자료: 404 와 422 구분하기</b> (눌러서 펼치기)</summary>

| 상태 코드 | 뜻 | 누가 정하나 |
|---|---|---|
| 422 | 보낸 값의 형식이 스키마에 맞지 않습니다 | FastAPI 가 함수를 실행하기 전에 |
| 404 | 형식은 맞지만 찾는 데이터가 없습니다 | 내 코드가 `HTTPException` 으로 |

</details>
