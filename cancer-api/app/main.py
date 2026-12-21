import os, socket
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data = load_breast_cancer(as_frame=True)
FEATURES = ["mean radius", "mean texture", "mean concave points",
            "worst area", "worst concave points"]
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
model.fit(data.data[FEATURES], data.target)          # target: 0=악성, 1=양성
VERSION = os.getenv("MODEL_VERSION", "v1")
NOTICE = "교육용 예시 모델입니다. 실제 진단에 사용할 수 없습니다."
app = FastAPI(title="cancer-api", description=NOTICE)

class Cell(BaseModel):
    mean_radius: float = Field(gt=0)
    mean_texture: float = Field(gt=0)
    mean_concave_points: float = Field(ge=0)
    worst_area: float = Field(gt=0)
    worst_concave_points: float = Field(ge=0)

@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION, "host": socket.gethostname()}

@app.post("/predict")
def predict(c: Cell):
    x = pd.DataFrame([list(c.model_dump().values())], columns=FEATURES)
    p = float(model.predict_proba(x)[0][0])           # 악성 확률
    return {"malignant_prob": round(p, 4),
            "label": "malignant" if p >= 0.5 else "benign",
            "notice": NOTICE, "version": VERSION, "host": socket.gethostname()}
