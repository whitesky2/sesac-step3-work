"""관리자 APIRouter 입니다. /admin 으로 시작하는 주소를 맡고, 모든 주소에서 관리자로 로그인했는지 확인합니다."""

from fastapi import APIRouter, Depends, HTTPException

from deps import ShopConnectionDep, require_admin
from schemas import Post, Product, ProductUpdate, to_product

# ---------- 설명: 묶음 전체에 붙이는 의존성 ----------
# dependencies: 이 묶음의 모든 주소에서 먼저 실행할 의존성입니다. 통과하지 못하면 엔드포인트 함수는 실행되지 않습니다
router = APIRouter(prefix="/admin", tags=["관리자"], dependencies=[Depends(require_admin)])


# ---------- 설명: PATCH 와 DELETE ----------
# PATCH: 데이터의 일부를 고칠 때 쓰는 메서드입니다
# DELETE: 데이터를 지울 때 쓰는 메서드입니다

# ---------- 예시 1: 상품 이름 고치기 ----------
# 요청 예: PATCH /admin/products/9, 헤더 Authorization: Bearer 관리자로 로그인해 받은 토큰, 본문 {"name": "재택근무 의자, 베이지"}
@router.patch("/products/{product_number}")
def rename_product(product_number: int, update: ProductUpdate, connection: ShopConnectionDep) -> Product:
    """상품 이름을 고치고 고친 상품을 돌려줍니다."""
    row = connection.execute(
        "UPDATE products SET name = ? WHERE product_number = ? RETURNING *",
        (update.name, product_number),
    ).fetchone()
    connection.commit()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{product_number}번 상품을 찾을 수 없습니다.")
    return to_product(row)


# ---------- 예시 2: 후기 지우기 ----------
# 요청 예: DELETE /admin/posts/40, 헤더 Authorization: Bearer 관리자로 로그인해 받은 토큰
@router.delete("/posts/{post_number}")
def delete_post(post_number: int, connection: ShopConnectionDep) -> Post:
    """후기 한 건을 지우고 지운 후기를 돌려줍니다."""
    row = connection.execute("DELETE FROM posts WHERE post_number = ? RETURNING *", (post_number,)).fetchone()
    connection.commit()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{post_number}번 글을 찾을 수 없습니다.")
    return Post.model_validate(row)
