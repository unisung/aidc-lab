"""노트북을 못 쓸 때의 대체 경로: python train.py → model.joblib 생성 (노트북 4번 칸과 같음)"""
import joblib, sklearn
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["mean radius", "mean texture", "mean concave points",
            "worst area", "worst concave points"]
df = load_breast_cancer(as_frame=True).frame
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
model.fit(df[FEATURES], df["target"])                 # 0=악성, 1=양성
joblib.dump({"model": model, "features": FEATURES, "sklearn": sklearn.__version__}, "model.joblib")
print("저장 완료: model.joblib  (scikit-learn", sklearn.__version__, ")")
