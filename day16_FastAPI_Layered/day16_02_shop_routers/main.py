"""쇼핑몰 API 의 시작 파일입니다. 앱을 만들고, 주소 묶음마다 나눈 APIRouter 를 등록합니다.

실행: uv run uvicorn main:app --reload
자동 문서: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from routers import admin, auth, categories, keys, products, posts

app = FastAPI(title="온라인 쇼핑몰")
# include_router: APIRouter 에 묶어 둔 엔드포인트를 앱에 등록합니다. 등록하지 않은 주소는 404 입니다
app.include_router(auth.router)  # /login, /me
app.include_router(keys.router)  # /api-keys
app.include_router(products.router)  # /products
app.include_router(categories.router)  # /categories
app.include_router(admin.router)  # /admin

# ---------- 직접 하기: APIRouter 등록 ----------
# TODO 1: routers/posts.py 에 만든 router 를 앱에 등록합니다. 위의 from routers import 줄에도 posts 를 더합니다
app.include_router(posts.router)

# 정적 파일: 사진처럼 만들어 둔 그대로 보내는 파일입니다
# StaticFiles: 폴더 하나를 주소에 연결해, 함수를 쓰지 않아도 그 안의 파일을 보냅니다. 예: /images/B07F2X8K62.jpg
app.mount("/images", StaticFiles(directory="images"))
