"""B15 LLM 간단 부하 테스트 (실습실 PC). 교육용 근사 측정
사용: python bench.py http://localhost:8000/v1 Qwen/Qwen3-1.7B      (vLLM)
      python bench.py http://localhost:11434/v1 qwen3:8b            (Ollama)
n은 스트리밍 조각 수로, 생성 토큰 수의 근사값이다."""
import asyncio, sys, time, statistics
from openai import AsyncOpenAI

BASE, MODEL = sys.argv[1], sys.argv[2]
client = AsyncOpenAI(base_url=BASE, api_key="EMPTY")

async def one():
    t0 = time.perf_counter(); first = None; n = 0
    s = await client.chat.completions.create(model=MODEL, stream=True, max_tokens=128,
        messages=[{"role": "user", "content": "AI 데이터센터를 설명해줘 /no_think"}])
    async for ch in s:
        if ch.choices and ch.choices[0].delta.content:
            first = first or time.perf_counter() - t0; n += 1
    return first or float("nan"), n

async def run(c):
    t0 = time.perf_counter()
    rs = await asyncio.gather(*[one() for _ in range(c)])
    wall = time.perf_counter() - t0
    print(f"동시 {c:>2}: TTFT 중앙값 {statistics.median(r[0] for r in rs):.2f}s, "
          f"처리량 {sum(r[1] for r in rs) / wall:.0f} tok/s")

asyncio.run(run(1))            # 예열 (첫 요청은 느림, 결과 버림)
for c in (1, 4, 8):
    asyncio.run(run(c))
