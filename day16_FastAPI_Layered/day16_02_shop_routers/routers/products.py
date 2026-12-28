"""상품 APIRouter 입니다. /products 로 시작하는 주소를 맡습니다."""

import math
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from deps import ShopConnectionDep
from schemas import Product, ProductPage, to_product

# ---------- 설명: APIRouter ----------
# APIRouter: 엔드포인트를 묶는 클래스입니다. 묶음마다 파일을 나누고 main.py 에서 앱에 등록합니다
# prefix: 이 묶음의 모든 주소 앞에 붙는 경로입니다. tags: /docs 화면에서 묶어 보여 줄 이름입니다
router = APIRouter(prefix="/products", tags=["상품"])


# ---------- 설명: 페이지네이션 ----------
# 페이지네이션: 긴 목록을 한 쪽씩 나눠 보내는 방법입니다
# LIMIT 과 OFFSET: SQL 에서 읽을 개수와 앞에서 건너뛸 개수입니다
# Query(): 쿼리 스트링(주소의 ? 뒤) 값의 범위를 정합니다. 범위를 벗어나면 422 로 답합니다

# ---------- 예시 1: 상품 목록 한 쪽 ----------
# 요청 예: GET /products?page=2&size=8  → 9번부터 16번까지 상품 8개
@router.get("")
def read_products(
    connection: ShopConnectionDep,
    page: Annotated[int, Query(ge=1, le=10000)] = 1,  # 쪽 번호. 보내지 않으면 1쪽입니다
    size: Annotated[int, Query(ge=1, le=40)] = 8,  # 한 쪽의 개수. 상한을 두어 한꺼번에 많이 읽지 않게 합니다
) -> ProductPage:
    """상품 목록을 한 쪽만 돌려줍니다."""
    total = connection.execute("SELECT COUNT(*) AS total FROM products").fetchone()["total"]

    offset = (page - 1) * size  # 앞쪽에서 건너뛸 개수
    rows = connection.execute(
        "SELECT * FROM products ORDER BY product_number LIMIT ? OFFSET ?",  # 순서를 정하지 않으면 같은 상품이 두 쪽에 나올 수 있습니다
        (size, offset),
    ).fetchall()

    items = [to_product(row) for row in rows]
    return ProductPage(items=items, page=page, size=size, total=total, total_pages=math.ceil(total / size))


# ---------- 예시 2: 번호로 상품 하나 찾기 ----------
# 요청 예: GET /products/9
@router.get("/{product_number}")
def read_product(product_number: int, connection: ShopConnectionDep) -> Product:
    """번호로 상품 하나를 돌려줍니다."""
    row = connection.execute("SELECT * FROM products WHERE product_number = ?", (product_number,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{product_number}번 상품을 찾을 수 없습니다.")
    return to_product(row)
