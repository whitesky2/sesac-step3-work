"""요청 스키마와 응답 스키마입니다. 여러 APIRouter 가 가져다 씁니다."""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """로그인할 때의 요청 본문입니다."""

    login_id: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=1, max_length=50)


class LoginResponse(BaseModel):
    """로그인하면 돌려주는 토큰입니다."""

    token: str


class IssuedKey(BaseModel):
    """발급한 API 키입니다."""

    api_key: str


class User(BaseModel):
    """회원의 정보입니다. 비밀번호 해시는 담지 않습니다."""

    login_id: str
    name: str
    role: str  # customer(고객) 또는 admin(관리자)


class Product(BaseModel):
    """상품 하나입니다."""

    product_number: int
    name: str
    category: str
    image_url: str  # DB 에는 사진 파일 이름만 있고, 응답에는 사진을 받을 주소를 담습니다


class ProductPage(BaseModel):
    """상품 목록 한 쪽입니다. 화면이 쪽 번호를 그릴 수 있게 전체 개수와 쪽수를 함께 보냅니다."""

    items: list[Product]
    page: int
    size: int
    total: int
    total_pages: int


class ProductUpdate(BaseModel):
    """상품 이름을 고칠 때의 요청 본문입니다."""

    name: str = Field(min_length=1)


class PostSummary(BaseModel):
    """게시판 목록에 보일 후기 한 줄입니다."""

    post_number: int
    product: str
    rating: int
    preview: str


class PostPage(BaseModel):
    """게시판 목록 한 쪽입니다."""

    items: list[PostSummary]
    page: int
    size: int
    total: int
    total_pages: int


class Post(BaseModel):
    """후기 한 건입니다."""

    post_number: int
    product: str
    rating: int
    content: str


def to_product(row: dict) -> Product:
    """DB 의 상품 한 행을 응답에 담을 상품으로 바꿉니다."""
    return Product(
        product_number=row["product_number"],
        name=row["name"],
        category=row["category"],
        image_url=f"/images/{row['image_file']}",
    )
