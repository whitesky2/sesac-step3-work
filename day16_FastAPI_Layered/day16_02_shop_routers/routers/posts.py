"""후기 게시판 APIRouter 입니다. /posts 로 시작하는 주소를 맡습니다."""

import math
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from deps import ShopConnectionDep, UserDep
from schemas import Post, PostPage

# ---------- 직접 하기: APIRouter 선언 ----------
# TODO 1: 후기 엔드포인트를 묶을 APIRouter 를 만듭니다. 주소 앞에 /posts 를 붙이고, /docs 에는 "후기 게시판" 으로 묶어 보여 줍니다
router = APIRouter(prefix="/posts", tags=["후기 게시판"])


# ---------- 직접 하기: 후기 목록 한 쪽 ----------
# TODO 1: GET /posts?page=2 처럼 후기 목록을 요청받는 데코레이터를 적습니다. prefix 뒤에 더 붙는 주소가 없으면 빈 문자열을 적습니다
# 목록에는 본문 전체가 아니라 앞 40자(preview)만 담아 응답을 작게 합니다
@router.get("")
def read_posts(
    connection: ShopConnectionDep,
    page: Annotated[int, Query(ge=1, le=10000)] = 1,
    size: Annotated[int, Query(ge=1, le=50)] = 10,
) -> PostPage:
    """후기 게시판 목록을 번호가 큰 글부터 한 쪽만 돌려줍니다."""
    total = connection.execute("SELECT COUNT(*) AS total FROM posts").fetchone()["total"]

    rows = connection.execute(
        "SELECT post_number, product, rating, substr(content, 1, 40) AS preview FROM posts ORDER BY post_number DESC LIMIT ? OFFSET ?",
        (size, (page - 1) * size),
    ).fetchall()

    return PostPage(items=rows, page=page, size=size, total=total, total_pages=math.ceil(total / size))


# ---------- 직접 하기: 번호로 후기 한 건 찾기 ----------
# TODO 2: GET /posts/39 처럼 글 번호가 든 요청을 받는 데코레이터를 적습니다. prefix 가 붙이는 /posts 는 빼고 적습니다
@router.get("/{post_number}")
def read_post(post_number: int, connection: ShopConnectionDep, user: UserDep) -> Post:
    """번호로 후기 한 건을 돌려줍니다."""
    post = connection.execute("SELECT * FROM posts WHERE post_number = ?", (post_number,)).fetchone()
    if post is None:
        raise HTTPException(status_code=404, detail=f"{post_number}번 글을 찾을 수 없습니다.")
    return post
