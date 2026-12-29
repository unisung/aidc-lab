"""B6 최고 모델 등록 + @champion. 사용: python register.py s<학번> [최소 재현율]
4일차 팀: A 서버에서 python register.py team<번호>"""
import os, sys
import mlflow
from mlflow import MlflowClient

SID = sys.argv[1] if len(sys.argv) > 1 else "s000"
MIN_RECALL = float(sys.argv[2]) if len(sys.argv) > 2 else 0.95
NAME = f"{SID}-cancer"
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))

best = mlflow.search_runs(experiment_names=[NAME],
         order_by=["metrics.malignant_recall DESC"]).iloc[0]
recall = best["metrics.malignant_recall"]
if recall < MIN_RECALL:                               # 평가 관문
    sys.exit(f"중단: 악성 재현율 {recall:.3f} < 기준 {MIN_RECALL}")

mv = mlflow.register_model(f"runs:/{best.run_id}/model", NAME)
MlflowClient().set_registered_model_alias(NAME, "champion", mv.version)
print(f"{NAME} v{mv.version} -> @champion (재현율 {recall:.3f})")
