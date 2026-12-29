"""B14 OpenAI 호환 API 호출 (vLLM·Ollama 공통). 사용: python chat.py <base_url> <model>
실습실 PC: PS> llm chat.py http://host.docker.internal:8000/v1 Qwen/Qwen3-1.7B
환경변수 MLFLOW_TRACKING_URI 가 있으면 호출 내용(질문·답·시간·토큰)이
MLflow 실험 "llm-chat" 의 Traces 탭에 자동 기록된다."""
import os, sys
from openai import OpenAI

if os.getenv("MLFLOW_TRACKING_URI"):
    import mlflow
    mlflow.set_experiment("llm-chat")
    mlflow.openai.autolog()          # 이후 OpenAI 호환 호출을 자동 기록

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/v1"
model = sys.argv[2] if len(sys.argv) > 2 else "Qwen/Qwen3-1.7B"
client = OpenAI(base_url=base, api_key="EMPTY")
r = client.chat.completions.create(
    model=model,
    messages=[{"role": "system", "content": "한국어로 간결하게 답하라."},
              {"role": "user", "content": "AI 데이터센터를 설명해줘 /no_think"}],
    max_tokens=256, temperature=0.7,
)
m = r.choices[0].message
think = getattr(m, "reasoning_content", None) or getattr(m, "reasoning", None)
if think:
    print("[생각]", think.strip()[:300])
print(m.content or "(본문 없음: 생각에 토큰을 다 썼습니다. max_tokens를 늘려 보세요)")
print(r.usage)
