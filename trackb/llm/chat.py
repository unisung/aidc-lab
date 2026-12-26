"""B14 OpenAI 호환 API 호출 (vLLM·Ollama 공통). 사용: python chat.py <base_url> <model>"""
import sys
from openai import OpenAI

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/v1"
model = sys.argv[2] if len(sys.argv) > 2 else "Qwen/Qwen3-1.7B"
client = OpenAI(base_url=base, api_key="EMPTY")
r = client.chat.completions.create(
    model=model,
    messages=[{"role": "system", "content": "한국어로 간결하게 답하라."},
              {"role": "user", "content": "AI 데이터센터를 설명해줘 /no_think"}],
    max_tokens=256, temperature=0.7,
)
print(r.choices[0].message.content)
print(r.usage)
