import os, socket, warnings
import joblib, sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

# 노트북(notebook/cancer_train.ipynb)에서 학습·저장한 모델을 읽기만 한다. 여기서는 학습하지 않는다.
MODEL_PATH = os.getenv("MODEL_PATH", "model.joblib")
bundle = joblib.load(MODEL_PATH)
model, FEATURES = bundle["model"], bundle["features"]
if bundle["sklearn"] != sklearn.__version__:
    warnings.warn(f"모델은 scikit-learn {bundle['sklearn']}로 저장, 지금은 {sklearn.__version__}. "
                  "requirements.txt 버전을 노트북과 맞추세요.")

VERSION = os.getenv("MODEL_VERSION", "v1")
NOTICE = "교육용 예시 모델입니다. 실제 진단에 사용할 수 없습니다."
app = FastAPI(title="cancer-api", description=NOTICE)

class Cell(BaseModel):                      # 노트북의 FEATURES 5개와 같은 순서
    mean_radius: float = Field(gt=0)
    mean_texture: float = Field(gt=0)
    mean_concave_points: float = Field(ge=0)
    worst_area: float = Field(gt=0)
    worst_concave_points: float = Field(ge=0)

@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION, "host": socket.gethostname(),
            "model_sklearn": bundle["sklearn"], "runtime_sklearn": sklearn.__version__}

@app.post("/predict")
def predict(c: Cell):                       # 노트북 3번 칸의 예측을 함수로 옮긴 것
    x = pd.DataFrame([list(c.model_dump().values())], columns=FEATURES)
    p = float(model.predict_proba(x)[0][0])           # 0번 클래스 = 악성 확률
    return {"malignant_prob": round(p, 4),
            "label": "malignant" if p >= 0.5 else "benign",
            "notice": NOTICE, "version": VERSION, "host": socket.gethostname()}
