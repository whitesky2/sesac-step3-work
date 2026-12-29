"""서버에 요청을 보내고 걸린 시간을 측정합니다(제공 파일, 고치지 않습니다).

요청 하나:    uv run python measure.py /count/stream  (이벤트를 받는 대로 한 줄씩 보여 줍니다)
요청 다섯 개: uv run python measure.py /sync 5
"""

import asyncio
import sys
import time

import httpx

SERVER = "http://127.0.0.1:8000"


async def send(client: httpx.AsyncClient, path: str, number: int, start: float, show: bool) -> None:
    """요청 하나를 보내고, 답의 첫 글을 받은 때와 응답이 끝난 때를 출력합니다."""
    first, name = None, ""
    async with client.stream("GET", path) as response:
        async for line in response.aiter_lines():
            now = time.perf_counter() - start
            if line.startswith("event: "):
                name = line.removeprefix("event: ")
            if first is None and name != "status":  # 진행 상황은 답의 글이 아닙니다
                first = now
            if show and line.startswith("data: "):
                print(f"{now:5.2f}초  {name}  {line.removeprefix('data: ')}")
    print(f"요청 {number}: 상태 코드 {response.status_code}, 첫 글 {first or 0:.2f}초, 끝 {time.perf_counter() - start:.2f}초")


async def main(path: str, count: int) -> None:
    """요청을 count 개 동시에 보내고 전체 시간을 출력합니다."""
    async with httpx.AsyncClient(base_url=SERVER, timeout=60) as client:
        start = time.perf_counter()
        await asyncio.gather(*(send(client, path, number, start, count == 1) for number in range(1, count + 1)))
        print(f"전체 {time.perf_counter() - start:.2f}초")


asyncio.run(main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1))
