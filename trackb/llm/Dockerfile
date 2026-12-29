# 실습실 PC용 LLM 클라이언트 (chat.py, bench.py 실행)
# 빌드: docker build -t aidc-llm-client .
FROM python:3.12-slim
RUN pip install --no-cache-dir openai "mlflow-skinny==3.19.0"
ENV GIT_PYTHON_REFRESH=quiet PYTHONUNBUFFERED=1
WORKDIR /w
