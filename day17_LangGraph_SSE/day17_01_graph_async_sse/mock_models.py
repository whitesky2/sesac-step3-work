"""00_mock_basics.py 와 01_mock_test.py 가 함께 쓰는 Mock 모델입니다. 완성된 코드입니다.

다른 파일이 import 하므로 이름에 번호를 붙이지 않습니다. 파이썬의 import 문에는 숫자로 시작하는 이름을 쓸 수 없습니다.
"""

from typing import Any

from langchain_core.messages import AIMessage
from langchain_core.runnables import Runnable, RunnableLambda
from langchain_typesafe import ChoiceAnswer, ClassifierResponse

# RunnableLambda(함수): 함수를 모델처럼 invoke 로 호출할 수 있게 합니다. Mock 모델을 직접 만들 때 씁니다


# ---------- 정해 둔 질문 유형을 고르는 분류기 ----------
def fake_classifier(question_type: str) -> Runnable:
    """무엇을 물어도 정해 둔 질문 유형을 고르는 가짜 분류기입니다. Jev 와 같은 형식으로 답합니다."""
    answer = ChoiceAnswer(type="choice", choice=question_type, probabilities={question_type: 1.0}, confidence=1.0)
    return RunnableLambda(lambda request: ClassifierResponse(model="mock", answers={"question_type": answer}))


# ---------- 받은 글을 기록하는 모델 ----------
def recording_llm(prompts: list[str]) -> Runnable:
    """받은 첫 메시지의 글을 prompts 에 모으고, 정해 둔 답을 하는 Mock 모델입니다."""

    def answer(messages: list) -> AIMessage:
        prompts.append(messages[0].text)
        return AIMessage("정해 둔 답입니다.")

    return RunnableLambda(answer)


# ---------- 오류를 내는 모델 ----------
def broken_model() -> Runnable:
    """호출하면 시간 초과 오류를 내는 Mock 모델입니다. 분류기와 답 모델 자리에 모두 넣을 수 있습니다."""

    def fail(request: Any) -> None:
        raise TimeoutError("모델이 시간 안에 답하지 않았습니다")

    return RunnableLambda(fail)
