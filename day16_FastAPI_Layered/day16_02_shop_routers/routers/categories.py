"""분류 APIRouter 입니다. /categories 로 시작하는 주소를 맡습니다."""

import math
from typing import Annotated

from fastapi import APIRouter, Query

from deps import ShopConnectionDep
from schemas import ProductPage, to_product

router = APIRouter(prefix="/categories", tags=["분류"])


# ---------- 예시: 한 분류의 상품 목록 ----------
# 요청 예: GET /categories/의자/products?page=2
@router.get("/{category}/products")
def read_category_products(
    category: str,
    connection: ShopConnectionDep,
    page: Annotated[int, Query(ge=1, le=10000)] = 1,
    size: Annotated[int, Query(ge=1, le=40)] = 8,
) -> ProductPage:
    """한 분류의 상품을 한 쪽만 돌려줍니다."""
    total = connection.execute("SELECT COUNT(*) AS total FROM products WHERE category = ?", (category,)).fetchone()["total"]

    rows = connection.execute(
        "SELECT * FROM products WHERE category = ? ORDER BY product_number LIMIT ? OFFSET ?",
        (category, size, (page - 1) * size),
    ).fetchall()

    items = [to_product(row) for row in rows]
    return ProductPage(items=items, page=page, size=size, total=total, total_pages=math.ceil(total / size))
