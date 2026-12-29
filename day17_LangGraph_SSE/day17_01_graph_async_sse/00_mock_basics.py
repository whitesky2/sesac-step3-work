"""1단계 첫 번째 파일: Mock 모델을 하나씩 실행해 보고, 작은 함수 하나를 테스트합니다. 진짜 모델을 호출하지 않아 키와 비용이 필요 없습니다.

배우는 것: 답을 정해 둔 모델, 질문 유형을 정해 둔 분류기, 받은 글을 기록하는 모델, 오류를 내는 모델 쓰기
직접 하기: 모델에 보낸 글에 책 제목이 있는지 확인하는 테스트 쓰기(TODO 1)

예시 보기:   uv run python 00_mock_basics.py
테스트 실행: uv run pytest 00_mock_basics.py -v
"""

import logging

from bookstore_graph import QUESTION_TYPE, SORRY_MESSAGE
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import HumanMessage
from langchain_core.runnables import Runnable
from mock_models import broken_model, fake_classifier, recording_llm

logger = logging.getLogger(__name__)

# ========== 1. Mock 모델 실행하기 ==========

# ---------- 설명: Mock 모델 ----------
# Mock 모델: 정해진 답만 하는 가짜 채팅 모델입니다. 테스트할 때 진짜 모델 자리에 넣습니다
# FakeListChatModel(responses=[답, ...]): 적어 둔 답을 차례로 돌려주는 Mock 모델입니다
# 예시 3~5 의 Mock 모델은 mock_models.py 에서 가져옵니다. 예시를 실행한 뒤 그 파일에서 만든 방법을 봅니다


# ---------- 예시 1: 정해 둔 답 ----------
def show_fixed_answer() -> None:
    """같은 질문을 두 번 보냅니다. 질문과 상관없이 정해 둔 답이 차례로 나옵니다."""
    llm = FakeListChatModel(responses=["첫 번째 답입니다.", "두 번째 답입니다."])
    print(llm.invoke("주문한 책 언제 와요?").text)
    print(llm.invoke("주문한 책 언제 와요?").text)


# ---------- 예시 2: 정해 둔 답을 나눠 보내기 ----------
def show_streaming_answer() -> None:
    """stream 으로 호출하면 답을 한 글자씩 나눠 보냅니다. 글이 이어서 나오는 화면을 비용 없이 확인할 때 씁니다."""
    llm = FakeListChatModel(responses=["31일에 도착합니다."])
    print(" / ".join(chunk.text for chunk in llm.stream("주문한 책 언제 와요?")))


# ---------- 예시 3: 정해 둔 질문 유형 ----------
# fake_classifier(질문 유형): 무엇을 물어도 정해 둔 질문 유형을 고르는 가짜 분류기입니다
def show_fake_classifier() -> None:
    """책을 추천해 달라고 해도 정해 둔 "배송 문의" 를 고릅니다."""
    result = fake_classifier("배송 문의").invoke({"state": "소설 추천해 줘", "questions": QUESTION_TYPE})
    print(result.choices["question_type"].choice)


# ---------- 예시 4: 받은 글 기록 ----------
# recording_llm(목록): 받은 글을 목록에 모으는 Mock 모델입니다
def show_recorded_prompt() -> None:
    """모델을 호출한 뒤, 모델이 받은 글을 출력합니다."""
    prompts: list[str] = []
    recording_llm(prompts).invoke([HumanMessage("소설 추천해 줘")])
    print(prompts)


# ---------- 예시 5: 오류 내기 ----------
# broken_model(): 호출하면 시간 초과 오류를 내는 Mock 모델입니다
def show_broken_model() -> None:
    """진짜 모델로는 원할 때 만들기 어려운 오류를 냅니다."""
    try:
        broken_model().invoke("소설 추천해 줘")
    except TimeoutError as error:
        print("오류:", error)


# ========== 2. Mock 모델로 함수 테스트하기 ==========

# ---------- 설명: 테스트할 함수 ----------
# 모델을 함수 안에서 만들지 않고 인자로 받습니다. 그래서 진짜 모델 자리에 Mock 모델을 넣을 수 있습니다
def introduce_book(llm: Runnable, title: str) -> str:
    """책을 한 문장으로 소개합니다. 모델이 오류를 내면 사과 문장으로 답합니다."""
    try:
        return llm.invoke([HumanMessage(f"{title} 책을 한 문장으로 소개해 줘")]).text
    except Exception as error:
        logger.warning("책을 소개하지 못했습니다: %r", error)
        return SORRY_MESSAGE


# ---------- 설명: pytest ----------
# pytest: 이름이 test_ 로 시작하는 함수를 찾아 실행하고, 통과와 실패를 알려 주는 테스트 도구입니다
# assert 조건: 조건이 맞으면 다음 줄로 가고, 틀리면 그 테스트가 실패합니다


# ---------- 예시 테스트: 모델의 답과 오류 ----------
def test_fixed_answer() -> None:
    """모델이 한 답을 그대로 돌려줍니다."""
    llm = FakeListChatModel(responses=["겨울에 읽기 좋은 여행 이야기입니다."])
    assert introduce_book(llm, "겨울 여행") == "겨울에 읽기 좋은 여행 이야기입니다."


def test_model_error() -> None:
    """모델이 오류를 내면 사과 문장으로 답합니다."""
    assert introduce_book(broken_model(), "겨울 여행") == SORRY_MESSAGE


# ---------- 직접 하기: 모델에 보낸 글 ----------
def test_title_in_prompt() -> None:
    """모델에 보낸 글에 책 제목이 있습니다."""
    # TODO 1: 받은 글을 기록하는 Mock 모델을 넣어 introduce_book 으로 "겨울 여행" 을 소개합니다
    # 모델이 받은 글에 "겨울 여행" 이 있는지 확인합니다
    # 함수: recording_llm(prompts) → 모델. 호출하면 prompts 에 ["받은 글"] 이 모입니다
    prompts = []
    result = introduce_book(recording_llm(prompts), "겨울여행")
    print(result)

    # assert 테스트할 함수 == 정답 (조건문으로 비교) True 통과, False 실패
    assert "겨울여행" in prompts[0]


if __name__ == "__main__":
    print("[예시 1] 정해 둔 답")
    show_fixed_answer()
    print("\n[예시 2] 정해 둔 답을 나눠 보내기")
    show_streaming_answer()
    print("\n[예시 3] 정해 둔 질문 유형")
    show_fake_classifier()
    print("\n[예시 4] 모델이 받은 글")
    show_recorded_prompt()
    print("\n[예시 5] 오류 내기")
    show_broken_model()
