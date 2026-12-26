"""B8 레지스트리의 @champion 모델을 서빙. 교육용, 진단 사용 불가"""
import os
import mlflow
from fastapi import FastAPI
from pydantic import BaseModel, Field

MODEL_URI = os.getenv("MODEL_URI", "models:/s000-cancer@champion")
model = mlflow.pyfunc.load_model(MODEL_URI)     # MLFLOW_TRACKING_URI 환경변수 사용
app = FastAPI(title="cancer-registry-api")

# B18에서 아래 두 줄의 주석을 해제하고 다시 빌드
# from prometheus_fastapi_instrumentator import Instrumentator
# Instrumentator().instrument(app).expose(app)

class Item(BaseModel):                           # 측정값 30개
    features: list[float] = Field(min_length=30, max_length=30)

@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_URI}

@app.post("/predict")
def predict(items: list[Item]):                  # 여러 건을 한 번에 (배치)
    preds = model.predict([i.features for i in items])
    return {"model": MODEL_URI, "notice": "교육용, 진단 사용 불가",
            "pred": ["malignant" if p == 0 else "benign" for p in preds]}
