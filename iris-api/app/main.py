from fastapi import FastAPI
from pydantic import BaseModel
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
import os, socket

iris = load_iris()
model = LogisticRegression(max_iter=1000).fit(iris.data, iris.target)
VERSION = os.getenv("MODEL_VERSION", "v1")
app = FastAPI(title="iris-api")

class Features(BaseModel):
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float

@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION, "host": socket.gethostname()}

@app.post("/predict")
def predict(f: Features):
    x = [[f.sepal_length, f.sepal_width, f.petal_length, f.petal_width]]
    i = int(model.predict(x)[0])
    return {"class": str(iris.target_names[i]),
            "prob": round(float(model.predict_proba(x)[0][i]), 4),
            "version": VERSION, "host": socket.gethostname()}
