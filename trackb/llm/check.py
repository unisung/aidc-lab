"""B14 실습 체크: 숫자로 확인하기. 교육용
사용 (실습실 PC, 가이드 7-1의 llm 함수):
  PS> llm check.py tok   http://host.docker.internal:8000 Qwen/Qwen3-1.7B      # 토큰 수: 한국어 vs 영어 (vLLM)
  PS> llm check.py temp  http://host.docker.internal:8000/v1 Qwen/Qwen3-1.7B   # 온도 0 vs 1.2
  PS> llm check.py think http://host.docker.internal:8000/v1 Qwen/Qwen3-1.7B   # 생각 켜기/끄기 토큰 수 (vLLM)
  PS> llm check.py temp  http://host.docker.internal:11434/v1 qwen3:8b         # Ollama도 같은 방법
"""
import sys, time, json, urllib.request

mode, base, model = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
root = base[:-3] if base.endswith("/v1") else base          # tok은 /v1 없이, 나머지는 /v1 붙여 씀
v1 = root + "/v1"
Q = "AI 데이터센터를 한 문장으로 설명해줘"
ollama = ":11434" in base

if mode == "tok":
    for t in ["AI data center", "AI 데이터센터", "Breast cancer diagnosis", "유방암 진단",
              "The model is served on a GPU.", "모델은 GPU에서 서빙된다."]:
        req = urllib.request.Request(f"{root}/tokenize", data=json.dumps({"model": model, "prompt": t}).encode(),
                                     headers={"Content-Type": "application/json"})
        r = json.loads(urllib.request.urlopen(req, timeout=30).read())
        print(f"{r['count']:>3} 토큰  {len(t):>3} 글자  {t}")
    print("→ 같은 뜻이라도 언어에 따라 토큰 수(= 비용·속도)가 다르다")
    sys.exit()

from openai import OpenAI
c = OpenAI(base_url=v1, api_key="EMPTY")
def ask(temp, think=False, max_tokens=60):
    extra = {} if ollama else {"chat_template_kwargs": {"enable_thinking": think}}
    msg = Q + ("" if think or not ollama else " /no_think")
    t0 = time.perf_counter()
    r = c.chat.completions.create(model=model, temperature=temp, max_tokens=max_tokens,
                                  messages=[{"role": "user", "content": msg}], extra_body=extra)
    m = r.choices[0].message
    text = (m.content or "").replace("<think>", "").replace("</think>", "").strip().replace("\n", " ")
    return text, r.usage.completion_tokens, time.perf_counter() - t0

if mode == "temp":
    for temp in (0, 0, 1.2, 1.2):
        text, n, s = ask(temp)
        print(f"온도 {temp:<3}: {text[:70]}")
    print("→ 온도 0은 두 번 다 같은 답, 1.2는 매번 다른 답")
elif mode == "think":
    for think in (False, True):
        text, n, s = ask(0.6, think=think, max_tokens=512)
        print(f"생각 {'켜기' if think else '끄기'}: 출력 토큰 {n:>4}개, {s:.1f}초")
    print("→ 생각을 켜면 같은 질문에 토큰(= 비용·시간)이 몇 배로 늘어난다")
else:
    print(__doc__)
