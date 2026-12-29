"""B15 LLM 간단 부하 테스트 (실습실 PC). 교육용 근사 측정
사용: python bench.py <base_url> <model> [--engine vllm|ollama] [--quant bf16|4bit] [--gpu "RTX 5060 8GB"]
  실습실 PC(Docker, 가이드 7-1의 llm 함수):
  PS> llm bench.py http://host.docker.internal:8000/v1 Qwen/Qwen3-1.7B --engine vllm --quant bf16
  PS> llm bench.py http://host.docker.internal:11434/v1 qwen3:8b --engine ollama --quant 4bit

결과는 항상 bench_<engine>_<model>.csv 로 저장된다.
환경변수 MLFLOW_TRACKING_URI 가 있으면 MLflow 실험 "llm-bench" 에도 자동 기록한다.
  (llm 함수가 -e MLFLOW_TRACKING_URI=http://<내 서버 IP>:5000 으로 넘겨 준다)
n은 스트리밍 조각 수로, 생성 토큰 수의 근사값이다(생각 토큰 포함)."""
import argparse, asyncio, csv, math, os, re, statistics, time
from openai import AsyncOpenAI

ap = argparse.ArgumentParser()
ap.add_argument("base"); ap.add_argument("model")
ap.add_argument("--engine", default="vllm")
ap.add_argument("--quant", default="bf16")
ap.add_argument("--gpu", default="RTX 5060 8GB")
a = ap.parse_args()
client = AsyncOpenAI(base_url=a.base, api_key="EMPTY")

async def one():
    t0 = time.perf_counter(); first = None; n = 0
    s = await client.chat.completions.create(model=a.model, stream=True, max_tokens=128,
        messages=[{"role": "user", "content": "AI 데이터센터를 설명해줘 /no_think"}])
    async for ch in s:
        d = ch.choices[0].delta if ch.choices else None
        # Qwen3 등은 '생각' 토큰을 reasoning(_content) 칸으로 보냄 → 본문과 함께 생성 토큰으로 셈
        txt = d and (d.content or getattr(d, "reasoning_content", None) or getattr(d, "reasoning", None))
        if txt:
            first = first or time.perf_counter() - t0; n += 1
    return first or float("nan"), n

async def run(c):
    t0 = time.perf_counter()
    rs = await asyncio.gather(*[one() for _ in range(c)])
    wall = time.perf_counter() - t0
    ttft = statistics.median(r[0] for r in rs)
    tps = sum(r[1] for r in rs) / wall
    print(f"동시 {c:>2}: TTFT 중앙값 {ttft:.2f}s, 처리량 {tps:.0f} tok/s")
    return ttft, tps

async def main():                # 이벤트 루프 하나 안에서 모두 측정 (접속 객체 재사용)
    await run(1)                 # 예열 (첫 요청은 느림, 결과 버림)
    return {c: await run(c) for c in (1, 4, 8)}

results = asyncio.run(main())

# 1) CSV 저장 (MLflow 연결이 안 될 때, 4일차 팀 MLflow로 모을 때: log_csv.py)
path = "bench_" + re.sub(r"[^A-Za-z0-9.-]+", "-", f"{a.engine}_{a.model}") + ".csv"
with open(path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["engine", "model", "quant", "gpu", "concurrency", "ttft_s", "tok_s"])
    for c, (ttft, tps) in results.items():
        w.writerow([a.engine, a.model, a.quant, a.gpu, c, f"{ttft:.3f}", f"{tps:.1f}"])
print("저장:", path)

# 2) MLflow 기록 (환경변수가 있을 때만)
if os.getenv("MLFLOW_TRACKING_URI"):
    import mlflow
    mlflow.set_experiment("llm-bench")
    with mlflow.start_run(run_name=f"{a.engine}-{a.model}"):
        mlflow.log_params({"engine": a.engine, "model": a.model, "quant": a.quant, "gpu": a.gpu})
        for c, (ttft, tps) in results.items():
            if not math.isnan(ttft):
                mlflow.log_metric("ttft_s", ttft, step=c)      # step = 동시 요청 수
            mlflow.log_metric("tok_s", tps, step=c)
        mlflow.log_artifact(path)
    print("MLflow 기록 완료 → 브라우저에서 실험 llm-bench 확인")
