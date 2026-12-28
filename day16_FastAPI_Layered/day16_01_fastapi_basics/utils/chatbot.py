"""온라인 서점의 상담 챗봇입니다(제공 파일, 고치지 않습니다).

Solar 가 서점의 책 목록을 보고 책을 추천합니다. 키는 저장소 맨 위 .env 의 UPSTAGE_API_KEY 를 읽습니다.
"""

import os
from typing import Any

from dotenv import load_dotenv
from langchain_upstage import ChatUpstage

SYSTEM_PROMPT = """너는 온라인 서점의 상담 직원이다. 손님의 질문에 맞는 책을 아래 목록에서 두 권까지 골라 추천한다.
- 책 제목과 가격은 목록에 있는 그대로 적는다. 목록에 없는 책은 말하지 않는다
- 맞는 책이 없으면 없다고 말하고, 배우고 싶은 분야를 묻는다
- 두 문장 안에서 존댓말로 답한다

[책 목록]
{books}"""


class BookChatbot:
    """Solar 모델을 한 번 준비해 두고, 질문에 맞는 책을 추천합니다."""

    def __init__(self) -> None:
        """키를 읽고 모델을 준비합니다. 키가 없으면 RuntimeError 로 멈춥니다."""
        print("챗봇을 준비합니다")
        load_dotenv()  # 이 폴더에서 위로 올라가며 .env 를 찾아 읽습니다
        if not os.getenv("UPSTAGE_API_KEY"):
            raise RuntimeError("UPSTAGE_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 에 UPSTAGE_API_KEY=키 한 줄을 적습니다.")
        self.llm = ChatUpstage(model="solar-mini-4-5", temperature=0)

    def answer(self, question: str, books: list[dict[str, Any]]) -> str:
        """질문과 책 목록을 Solar 에 보내고 답을 돌려줍니다. 부를 때마다 비용이 듭니다."""
        print("챗봇이 답을 만듭니다")
        book_list = "\n".join(f"- {book['title']} ({book['category']}, {book['price']}원)" for book in books)
        return self.llm.invoke([("system", SYSTEM_PROMPT.format(books=book_list)), ("user", question)]).text

    def close(self) -> None:
        """Solar 와 맺은 연결을 닫습니다. 서버가 꺼질 때 부릅니다."""
        self.llm.root_client.close()
