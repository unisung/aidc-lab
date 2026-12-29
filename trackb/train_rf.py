"""B4 도전·4일차 팀 실험: 랜덤 포레스트를 같은 실험에 기록
사용: python train_rf.py s<학번>            (내 서버 MLflow)
      MLFLOW_TRACKING_URI=http://<A 서버 IP>:5000 python train_rf.py team<번호>   (4일차 팀 MLflow)"""
import os, sys
import mlflow, mlflow.sklearn
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

SID = sys.argv[1] if len(sys.argv) > 1 else "s000"
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
mlflow.set_experiment(f"{SID}-cancer")
X, y = load_breast_cancer(return_X_y=True)           # 0=악성, 1=양성
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, random_state=42)

for N in [50, 100, 200]:
    with mlflow.start_run(run_name=f"RF N={N}"):
        # 트리 모델은 특성 크기에 영향을 받지 않아 StandardScaler가 필요 없음
        # random_state 고정 → 다시 실행해도 같은 결과 (재현성)
        m = RandomForestClassifier(n_estimators=N, random_state=42).fit(Xtr, ytr)
        p = m.predict(Xte)
        mlflow.log_params({"algo": "random_forest", "n_estimators": N})
        mlflow.log_metrics({"accuracy": m.score(Xte, yte),
            "malignant_recall": recall_score(yte, p, pos_label=0),
            "auc": roc_auc_score(yte, m.predict_proba(Xte)[:, 1])})
        # MLflow 3.x는 skops 형식으로 저장하며 트리 구조(Tree)를 기본으로 신뢰하지 않음.
        # 직접 만든 모델이므로 이 형식 하나만 신뢰한다고 명시 (목록 전체를 허용하지 않기)
        mlflow.sklearn.log_model(m, name="model", skops_trusted_types=["sklearn.tree._tree.Tree"])
        print(f"RF N={N} 기록 완료")
