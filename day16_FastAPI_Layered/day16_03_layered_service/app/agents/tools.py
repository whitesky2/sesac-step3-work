"""에이전트 계층: 에이전트가 쓰는 도구 둘입니다. 데이터 접근 계층(app/db/)의 함수로 상품과 주문을 읽습니다."""

import logging
import sqlite3
from dataclasses import dataclass

from langchain.tools import ToolRuntime, tool

from app.db import order_store, product_store

logger = logging.getLogger(__name__)


# ---------- 설명: 도구와 실행 컨텍스트 ----------
# 도구: 에이전트가 필요할 때 골라 쓰는 함수입니다. 모델은 함수 이름, docstring, 인자를 보고 도구를 고릅니다
# 실행 컨텍스트: 에이전트를 실행할 때 코드가 도구에 넘겨주는 값입니다. 모델에는 보이지 않고, 도구는 runtime.context 로 읽습니다
# 회원 번호를 모델이 정하는 인자로 두면 다른 회원의 주문을 읽을 수 있어, 로그인한 회원의 번호를 여기에 담습니다
@dataclass
class ShopContext:
    """도구에 넘겨줄 DB 연결과 회원 번호입니다."""

    connection: sqlite3.Connection
    user_number: int


# ---------- 예시 1: 상품 찾기 ----------
@tool
def find_category_products(category: str, runtime: ToolRuntime[ShopContext]) -> str:
    """한 분류의 상품 번호, 이름, 재고를 찾습니다. category 는 의자, 소파, 조명, 화분 가운데 하나입니다."""
    logger.info("find_category_products(%s)", category)
    products = product_store.find_products(runtime.context.connection, category, limit=20, offset=0)
    if not products:
        return f"{category} 분류의 상품이 없습니다. 분류는 의자, 소파, 조명, 화분입니다."
    return "\n".join(f"{product['product_number']}번 {product['name']}: 재고 {product['stock']}개" for product in products)


# ---------- 예시 2: 내 주문 찾기 ----------
@tool
def get_my_orders(runtime: ToolRuntime[ShopContext]) -> str:
    """지금 로그인한 고객 본인의 주문 내역을 최근 것부터 찾습니다. 다른 사람의 주문은 찾을 수 없습니다."""
    logger.info("get_my_orders()")
    orders = order_store.find_orders(runtime.context.connection, runtime.context.user_number)
    if not orders:
        return "주문 내역이 없습니다."
    return "\n".join(f"{order['created_at']} {order['product_name']} {order['quantity']}개 {order['status']}" for order in orders)
