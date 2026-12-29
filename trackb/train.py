"""B4 MLflow 실험 기록. 사용: python train.py s<학번>
4일차 팀: MLFLOW_TRACKING_URI=http://<A 서버 IP>:5000 python train.py team<번호>"""
import os, sys
import mlflow, mlflow.sklearn
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SID = sys.argv[1] if len(sys.argv) > 1 else "s000"
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
mlflow.set_experiment(f"{SID}-cancer")
X, y = load_breast_cancer(return_X_y=True)           # 0=악성, 1=양성
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, random_state=42)

for C in [0.01, 0.1, 1.0, 10.0]:
    with mlflow.start_run(run_name=f"C={C}"):
        m = make_pipeline(StandardScaler(),
                          LogisticRegression(C=C, max_iter=2000)).fit(Xtr, ytr)
        p = m.predict(Xte)
        mlflow.log_param("C", C)
        mlflow.log_metrics({"accuracy": m.score(Xte, yte),
            "malignant_recall": recall_score(yte, p, pos_label=0),
            "auc": roc_auc_score(yte, m.predict_proba(Xte)[:, 1])})
        mlflow.sklearn.log_model(m, name="model")
        print(f"C={C} 기록 완료")
