"""상담 이벤트를 받는 대로 걸린 시간과 함께 보여 줍니다(제공 파일, 고치지 않습니다).

실행: API 서버를 켠 뒤 다른 터미널에서 uv run python watch_chat.py "재고가 있는 의자를 추천해 줘"
"""

import sys
import time
import uuid

import httpx

SERVER = "http://127.0.0.1:8000"
question = sys.argv[1] if len(sys.argv) > 1 else "재고가 있는 의자를 추천해 줘"

login = httpx.post(f"{SERVER}/login", json={"login_id": "hong", "password": "hong1234"}).raise_for_status()  # 연습용 고객 계정
headers = {"Authorization": f"Bearer {login.json()['token']}"}
body = {"question": question, "conversation_id": uuid.uuid4().hex}  # 실행할 때마다 새 대화로 묻습니다

start, name = time.perf_counter(), ""
with httpx.stream("POST", f"{SERVER}/chat/stream", json=body, headers=headers, timeout=60) as response:
    print("상태 코드", response.status_code)
    for line in response.iter_lines():
        if line.startswith("event: "):
            name = line.removeprefix("event: ")
        if line.startswith("data: "):
            print(f"{time.perf_counter() - start:5.2f}초  {name}  {line.removeprefix('data: ')}")
